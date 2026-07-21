#!/usr/bin/env python3

from __future__ import annotations

import json
import os
import sys
import time
from typing import Any

import httpx
import numpy as np
from sklearn.preprocessing import normalize

_IS_TTY: bool = sys.stdout.isatty()

if _IS_TTY:
    RESET = "\033[0m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    YELLOW = "\033[93m"
else:
    RESET = GREEN = RED = BOLD = DIM = CYAN = YELLOW = ""

D1_API_URL: str = os.getenv("D1_API_URL", "http://localhost:8787")
CF_AI_GATEWAY_URL: str = os.getenv(
    "CF_AI_GATEWAY_URL",
    "https://gateway.ai.cloudflare.com/v1/9f26393d5ba4186296b36e2af8714b1c/evidence-eu-gateway",
)
EMBEDDING_MODEL: str = "@cf/google/embeddinggemma-300m"
EMBEDDING_DIM: int = 768
DRY_RUN: bool = os.getenv("DRY_RUN", "").lower() in ("1", "true", "yes")

UMAP_N_NEIGHBORS = 5
UMAP_MIN_DIST = 0.0
UMAP_COMPONENTS = 10

CLUSTER_MIN_SIZE = 2
CLUSTER_MIN_SAMPLES = 1

TOPIC_AREAS: list[str] = [
    "freedom_of_movement",
    "professional_qualifications",
    "employment_rights",
    "social_security",
    "equal_treatment",
    "cross_border_services",
]

TOPIC_AREA_MAP: dict[str, int] = {t: i for i, t in enumerate(TOPIC_AREAS)}


def _hr() -> None:
    print("-" * 72)


def fetch_documents(http: httpx.Client) -> list[dict[str, Any]]:
    resp = http.get(f"{D1_API_URL}/api/v1/documents/", timeout=30)
    resp.raise_for_status()
    docs = resp.json().get("documents", resp.json())
    print(f"  Fetched {len(docs)} documents from D1")
    return docs


def embed_documents(
    http: httpx.Client, docs: list[dict[str, Any]]
) -> tuple[np.ndarray, list[str], list[str]]:
    texts: list[str] = []
    doc_ids: list[str] = []
    for doc in docs:
        text = doc.get("text") or doc.get("content", "")
        if not text:
            continue
        doc_id = doc.get("doc_id") or doc.get("id", "")
        if not doc_id:
            continue
        texts.append(text[:4096])
        doc_ids.append(doc_id)

    print(f"  Embedding {len(texts)} documents via {EMBEDDING_MODEL} ...")
    embeddings = np.zeros((len(texts), EMBEDDING_DIM), dtype=np.float32)
    t0 = time.monotonic()

    for i, (doc_id, text) in enumerate(zip(doc_ids, texts, strict=False)):
        payload = {"input": text, "model": EMBEDDING_MODEL}
        url = f"{CF_AI_GATEWAY_URL}/huggingface/{EMBEDDING_MODEL}"
        for attempt in range(3):
            try:
                resp = http.post(url, json=payload, timeout=30)
                resp.raise_for_status()
                data = resp.json()
                vec = data.get("data", [{}])[0].get("embedding") or data.get("embedding")
                if vec and len(vec) == EMBEDDING_DIM:
                    embeddings[i] = np.array(vec, dtype=np.float32)
                    break
            except Exception as exc:
                if attempt < 2:
                    time.sleep(1)
                else:
                    print(f"  {RED}FAIL{RESET} embedding {doc_id}: {exc}")

        if (i + 1) % 10 == 0 or i == len(texts) - 1:
            elapsed = time.monotonic() - t0
            print(f"  [{i + 1}/{len(texts)}]  {elapsed:.1f}s")

    elapsed = time.monotonic() - t0
    print(f"  Embedded {len(texts)} docs  [{elapsed:.1f}s]")
    return embeddings, doc_ids, texts


def build_umap(emb_norm: np.ndarray) -> np.ndarray:
    from umap import UMAP

    print(f"  UMAP: {emb_norm.shape[0]} docs -> {UMAP_COMPONENTS}-d ...")
    t0 = time.monotonic()
    reducer = UMAP(
        n_components=UMAP_COMPONENTS,
        n_neighbors=UMAP_N_NEIGHBORS,
        min_dist=UMAP_MIN_DIST,
        metric="euclidean",
        random_state=42,
    )
    proj = reducer.fit_transform(emb_norm).astype(np.float32)
    print(f"  UMAP done  [{time.monotonic() - t0:.1f}s]")
    return proj


def run_clustering(
    emb_10d: np.ndarray,
    texts: list[str],
    doc_ids: list[str],
) -> dict[str, Any]:
    from bertopic import BERTopic
    from hdbscan import HDBSCAN
    from scipy.cluster.hierarchy import fcluster, linkage
    from sklearn.feature_extraction.text import CountVectorizer

    print("  Fitting HDBSCAN (leaf, min_cluster_size=2, min_samples=1) ...")
    t0 = time.monotonic()

    hdbscan_model = HDBSCAN(
        min_cluster_size=CLUSTER_MIN_SIZE,
        min_samples=CLUSTER_MIN_SAMPLES,
        metric="euclidean",
        cluster_selection_method="leaf",
        core_dist_n_jobs=-1,
    )

    vectorizer_model = CountVectorizer(stop_words="english", min_df=1)

    topic_model = BERTopic(
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        calculate_probabilities=False,
        verbose=False,
    )

    topics_fine, _ = topic_model.fit_transform(texts, embeddings=emb_10d)
    n_fine = len({t for t in topics_fine if t >= 0})
    n_noise = sum(1 for t in topics_fine if t == -1)
    print(f"  Fine: {n_fine} clusters, {n_noise} noise  [{time.monotonic() - t0:.1f}s]")

    fine_topics = _extract_topic_records(topic_model)
    broad_labels = _assign_broad_labels(texts, doc_ids)

    if n_fine >= 2:
        fine_ids = sorted({int(lbl) for lbl in topics_fine if lbl >= 0})
        centroids = np.stack(
            [emb_10d[np.array(topics_fine) == fid].mean(axis=0) for fid in fine_ids]
        )
        Z = linkage(centroids, method="ward", metric="euclidean")
        n_mid_target = min(int(n_fine * 0.4), max(1, n_fine - 1))
        cut = fcluster(Z, t=n_mid_target, criterion="maxclust")
        fine_to_mid: dict[int, int] = {fid: int(cut[i]) - 1 for i, fid in enumerate(fine_ids)}
        topics_mid = [fine_to_mid.get(int(t), -1) for t in topics_fine]
        topic_model.update_topics(
            texts, topics=topics_mid, vectorizer_model=topic_model.vectorizer_model
        )
        mid_topics = _extract_topic_records(topic_model)
    else:
        topics_mid = list(topics_fine)
        mid_topics = dict(fine_topics)

    result: dict[str, Any] = {
        "fine_labels": {},
        "mid_labels": {},
        "broad_labels": {},
        "fine_topics": {str(k): v for k, v in fine_topics.items()},
        "mid_topics": {str(k): v for k, v in mid_topics.items()},
    }

    for i, doc_id in enumerate(doc_ids):
        result["fine_labels"][doc_id] = int(topics_fine[i])
        result["mid_labels"][doc_id] = int(topics_mid[i])
        result["broad_labels"][doc_id] = broad_labels.get(doc_id, -1)

    return result


def _extract_topic_records(topic_model) -> dict[int, dict]:
    info = topic_model.get_topic_info()
    recs: dict[int, dict] = {}
    for _, row in info.iterrows():
        tid = int(row["Topic"])
        top_words = [w for w, _ in topic_model.get_topic(tid)[:10]] if tid >= 0 else []
        recs[tid] = {
            "id": tid,
            "size": int(row["Count"]),
            "name": str(row["Name"]),
            "top_words": top_words,
        }
    return recs


def _assign_broad_labels(texts: list[str], doc_ids: list[str]) -> dict[str, int]:
    broad: dict[str, int] = {}
    keywords: dict[str, list[str]] = {
        "freedom_of_movement": [
            "free movement",
            "residence",
            "citizens",
            "border",
            "schengen",
            "visa",
            "freizügigkeit",
            "libre circulation",
            "aufenthalt",
            "séjour",
        ],
        "professional_qualifications": [
            "professional qualification",
            "diploma",
            "recognition",
            "regulated profession",
            "berufsqualifikation",
            "qualification professionnelle",
        ],
        "employment_rights": [
            "working time",
            "worker",
            "employment",
            "redundancy",
            "collective",
            "arbeitnehmer",
            "travailleur",
            "arbeitszeit",
            "temps de travail",
        ],
        "social_security": [
            "social security",
            "social protection",
            "pension",
            "health insurance",
            "sozialversicherung",
            "sécurité sociale",
            "coordination",
        ],
        "equal_treatment": [
            "equal treatment",
            "discrimination",
            "equality",
            "non-discrimination",
            "gleichbehandlung",
            "égalité de traitement",
        ],
        "cross_border_services": [
            "cross-border",
            "digital",
            "service",
            "procurement",
            "data protection",
            "grenzüberschreitend",
            "transfrontière",
            "marché unique",
        ],
    }

    for doc_id, text in zip(doc_ids, texts, strict=False):
        text_lower = text.lower()
        scores: dict[str, int] = {}
        for area, kws in keywords.items():
            scores[area] = sum(1 for kw in kws if kw.lower() in text_lower)
        if any(v > 0 for v in scores.values()):
            best = max(scores, key=scores.get)
            broad[doc_id] = TOPIC_AREA_MAP[best]
        else:
            broad[doc_id] = -1

    return broad


def write_to_d1(http: httpx.Client, result: dict[str, Any], doc_ids: list[str]) -> None:
    fine_topics = result["fine_topics"]
    mid_topics = result["mid_topics"]

    for doc_id in doc_ids:
        fine_id = result["fine_labels"].get(doc_id, -1)
        mid_id = result["mid_labels"].get(doc_id, -1)
        broad_id = result["broad_labels"].get(doc_id, -1)

        fine_label = fine_topics.get(str(fine_id), {}).get("name", f"cluster_{fine_id}")
        mid_label = mid_topics.get(str(mid_id), {}).get("name", f"cluster_{mid_id}")
        broad_label = TOPIC_AREAS[broad_id] if broad_id >= 0 else "unassigned"

        fine_terms = json.dumps(fine_topics.get(str(fine_id), {}).get("top_words", []))
        mid_terms = json.dumps(mid_topics.get(str(mid_id), {}).get("top_words", []))

        rows = [
            (doc_id, "fine", fine_id, fine_label, fine_terms, broad_label, None),
            (doc_id, "mid", mid_id, mid_label, mid_terms, broad_label, None),
            (doc_id, "broad", broad_id, broad_label, "[]", broad_label, None),
        ]

        for row in rows:
            if DRY_RUN:
                continue
            try:
                http.post(
                    f"{D1_API_URL}/api/v1/query",
                    json={
                        "sql": (
                            "INSERT OR REPLACE INTO document_clusters "
                            "(doc_id, level, cluster_id, cluster_label, top_terms, topic_area, sil_score) "
                            "VALUES (?, ?, ?, ?, ?, ?, ?)"
                        ),
                        "params": list(row),
                    },
                    timeout=10,
                )
            except Exception as exc:
                print(f"  {YELLOW}WARN{RESET} D1 write failed for {doc_id}: {exc}")


def run() -> int:
    print(f"\n{BOLD}EvidenceEU — Corpus Clustering{RESET}")
    print(f"  Model   : {EMBEDDING_MODEL}")
    print("  Docs    : ~55 EUR-Lex seed documents")
    print("  Method  : EmbeddingGemma -> UMAP -> HDBSCAN + BERTopic")
    print("  Levels  : fine / mid / broad (6 topic areas)")
    if DRY_RUN:
        print(f"  {YELLOW}Mode    : DRY RUN (no D1 writes){RESET}")
    _hr()

    with httpx.Client(timeout=60) as http:
        docs = fetch_documents(http)

        if not docs:
            print(f"  {RED}No documents found{RESET}")
            return 1

        embeddings, doc_ids, texts = embed_documents(http, docs)
        if len(doc_ids) == 0:
            print(f"  {RED}No documents to cluster{RESET}")
            return 1

        emb_norm = normalize(embeddings, norm="l2").astype(np.float32)
        emb_10d = build_umap(emb_norm)

        result = run_clustering(emb_10d, texts, doc_ids)

        if not DRY_RUN:
            print("\n  Writing to D1 ...")
            write_to_d1(http, result, doc_ids)

    _hr()
    n_fine = len({v for v in result["fine_labels"].values() if v >= 0})
    n_mid = len({v for v in result["mid_labels"].values() if v >= 0})
    n_broad = len({v for v in result["broad_labels"].values() if v >= 0})
    print(f"  Fine  clusters: {n_fine}")
    print(f"  Mid   clusters: {n_mid}")
    print(f"  Broad clusters: {n_broad}")
    print(f"\n{GREEN}Done{RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
