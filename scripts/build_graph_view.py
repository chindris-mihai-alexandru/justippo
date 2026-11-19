#!/usr/bin/env python3

from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

import httpx
import networkx as nx
import numpy as np
from sklearn.preprocessing import normalize

from scripts._shared import (
    BOLD,
    CF_AI_GATEWAY_URL,
    D1_API_URL,
    GREEN,
    RED,
    RESET,
    YELLOW,
    fetch_documents,
)
from scripts._shared import (
    hr as _hr,
)

SIMILARITY_THRESHOLD: float = float(os.getenv("SIM_THRESHOLD", "0.0"))
TARGET_DEGREE: float = 7.0
OUTPUT_DIR = Path(__file__).parent.parent / "frontend" / "public" / "graph"

_GRAPHOLOGY_CDN = "https://cdn.jsdelivr.net/npm/graphology@0.25.3/dist/graphology.umd.min.js"
_SIGMA_CDN = "https://cdn.jsdelivr.net/npm/sigma@2.4.0/build/sigma.min.js"

CLUSTER_COLOURS = [
    "#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00", "#a65628",
    "#f781bf", "#999999", "#66c2a5", "#fc8d62", "#8da0cb", "#e78ac3",
    "#a6d854", "#ffd92f", "#e5c494", "#1b9e77", "#d95f02", "#7570b3",
    "#e7298a", "#66a61e", "#e6ab02", "#a6761d", "#666666",
]

_ENTITY_COLOUR = "#fbbf24"

EMBEDDING_MODEL: str = "@cf/google/embeddinggemma-300m"
EMBEDDING_DIM: int = 768

HYBRID_ALPHA: float = 0.7


def _cluster_colour(cluster_id: int) -> str:
    if cluster_id < 0:
        return "#475569"
    return CLUSTER_COLOURS[cluster_id % len(CLUSTER_COLOURS)]


def _fetch_vendor_js(cache_dir: Path) -> tuple[str, str]:
    vendor_dir = cache_dir / "vendor"
    vendor_dir.mkdir(parents=True, exist_ok=True)

    def _get(url: str, name: str) -> str:
        dest = vendor_dir / name
        if not dest.exists():
            print(f"  Downloading {name} ...")
            with urllib.request.urlopen(url, timeout=30) as resp:
                dest.write_bytes(resp.read())
            print(f"  Cached -> {dest}  ({dest.stat().st_size // 1024:,} KB)")
        return dest.read_text(encoding="utf-8")

    return _get(_GRAPHOLOGY_CDN, "graphology.min.js"), _get(_SIGMA_CDN, "sigma.min.js")


def fetch_clusters(http: httpx.Client) -> dict[str, dict[str, Any]]:
    resp = http.get(f"{D1_API_URL}/api/v1/clusters/", timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data if isinstance(data, dict) else {}


def embed_documents(http: httpx.Client, texts: list[str]) -> list[list[float]]:
    url = f"{CF_AI_GATEWAY_URL}/huggingface/{EMBEDDING_MODEL}"
    all_embeddings: list[list[float]] = []
    t0 = time.monotonic()

    for i, text in enumerate(texts):
        try:
            resp = http.post(url, json={"input": text[:4096]}, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            vec = data.get("data", [{}])[0].get("embedding") or data.get("embedding")
            all_embeddings.append(vec if vec else [0.0] * EMBEDDING_DIM)
        except Exception:
            all_embeddings.append([0.0] * EMBEDDING_DIM)

        if (i + 1) % 10 == 0 or i == len(texts) - 1:
            print(f"  [{i + 1}/{len(texts)}]  {time.monotonic() - t0:.1f}s")

    return all_embeddings


def compute_umap_2d(emb_norm: np.ndarray) -> np.ndarray:
    from umap import UMAP

    print(f"  UMAP 2D: {emb_norm.shape[0]} docs ...")
    t0 = time.monotonic()
    reducer = UMAP(
        n_components=2, n_neighbors=15, min_dist=0.1,
        metric="euclidean", random_state=42,
    )
    proj = reducer.fit_transform(emb_norm).astype(np.float32)
    print(f"  UMAP done  [{time.monotonic() - t0:.1f}s]")
    return proj


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def _compute_term_signatures(
    texts: list[str],
    max_features: int = 500,
    top_k: int = 20,
) -> list[set[str]]:
    from sklearn.feature_extraction.text import CountVectorizer

    vec = CountVectorizer(
        stop_words="english",
        max_features=max_features,
        min_df=2,
        max_df=0.85,
    )
    mat = vec.fit_transform(texts)
    feature_names = vec.get_feature_names_out()
    signatures: list[set[str]] = []
    for i in range(mat.shape[0]):
        row = mat[i].toarray().flatten()
        top_indices = row.argsort()[::-1][:top_k]
        signatures.append({feature_names[idx] for idx in top_indices if row[idx] > 0})
    return signatures


def _jaccard_similarity(a: set[str], b: set[str]) -> float:
    union = len(a | b)
    if union == 0:
        return 0.0
    return len(a & b) / union


def _hybrid_similarity(
    emb_i: np.ndarray,
    emb_j: np.ndarray,
    terms_i: set[str],
    terms_j: set[str],
    alpha: float = HYBRID_ALPHA,
) -> float:
    cos_sim = float(np.dot(emb_i, emb_j))
    jac_sim = _jaccard_similarity(terms_i, terms_j)
    return alpha * cos_sim + (1.0 - alpha) * jac_sim


def _auto_tune_threshold(
    emb_norm: np.ndarray,
    target_degree: float = TARGET_DEGREE,
) -> float:
    lo, hi = 0.70, 0.99
    n = emb_norm.shape[0]
    print(f"  Auto-tuning threshold for mean degree ~ {target_degree:.1f} ...")
    for _ in range(10):
        mid_t = (lo + hi) / 2
        edge_count = 0
        for i in range(n):
            for j in range(i + 1, n):
                if np.dot(emb_norm[i], emb_norm[j]) >= mid_t:
                    edge_count += 1
        deg = 2.0 * edge_count / n
        print(f"    threshold={mid_t:.4f}  mean_degree={deg:.2f}")
        if deg > target_degree:
            lo = mid_t
        else:
            hi = mid_t
    t = (lo + hi) / 2
    print(f"  Final threshold: {t:.4f}")
    return t


def build_graph(
    emb_norm: np.ndarray,
    doc_ids: list[str],
    threshold: float,
    term_sigs: list[set[str]] | None = None,
) -> nx.Graph:
    G = nx.Graph()
    for did in doc_ids:
        G.add_node(did)

    edge_count = 0
    t0 = time.monotonic()
    for i in range(len(doc_ids)):
        for j in range(i + 1, len(doc_ids)):
            if term_sigs:
                sim = _hybrid_similarity(emb_norm[i], emb_norm[j], term_sigs[i], term_sigs[j])
            else:
                sim = float(np.dot(emb_norm[i], emb_norm[j]))
            if sim >= threshold:
                G.add_edge(doc_ids[i], doc_ids[j], weight=round(sim, 4))
                edge_count += 1
        if (i + 1) % 20 == 0:
            print(f"    {i + 1}/{len(doc_ids)} rows  {edge_count} edges  [{time.monotonic() - t0:.1f}s]")

    print(f"  Graph: {G.number_of_nodes():,} nodes  {G.number_of_edges():,} edges")
    return G


def build_node_data(
    G: nx.Graph,
    docs: list[dict[str, Any]],
    doc_ids: list[str],
    labels: dict[str, dict[str, Any]],
    umap_2d: np.ndarray,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    degrees = dict(G.degree())
    max_deg = max(degrees.values()) if degrees else 1
    doc_map: dict[str, dict[str, Any]] = {d.get("doc_id") or d.get("id", ""): d for d in docs}

    nodes: list[dict[str, Any]] = []
    for i, doc_id in enumerate(doc_ids):
        doc = doc_map.get(doc_id, {})
        title = doc.get("regulation_id") or doc.get("title", doc_id)
        broad_id = -1
        mid_topic = ""
        broad_topic = ""
        if doc_id in labels:
            broad_id = labels[doc_id].get("broad_cluster", -1)
            mid_topic = labels[doc_id].get("mid_label", "")
            broad_topic = labels[doc_id].get("broad_label", "")
        deg = degrees.get(doc_id, 0)
        size = round(3.0 + (deg / max_deg) * 12.0, 2)
        x = float(umap_2d[i, 0]) if i < len(umap_2d) else 0.0
        y = float(umap_2d[i, 1]) if i < len(umap_2d) else 0.0

        nodes.append({
            "id": doc_id,
            "label": str(title)[:50],
            "title": str(title),
            "x": round(x, 5),
            "y": round(y, 5),
            "size": size,
            "color": _cluster_colour(broad_id),
            "broad_cluster": broad_id,
            "mid_topic": mid_topic,
            "broad_topic": broad_topic,
            "degree": deg,
        })

    edges: list[dict[str, Any]] = [
        {"source": u, "target": v, "weight": round(float(d.get("weight", 1.0)), 4)}
        for u, v, d in G.edges(data=True)
    ]

    return nodes, edges


def generate_sigma_html(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    graphology_js: str,
    sigma_js: str,
) -> str:
    nodes_json = json.dumps(nodes, separators=(",", ":"))
    edges_json = json.dumps(edges, separators=(",", ":"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>EvidenceEU Document Similarity Graph</title>
  <style>
    html, body {{ margin:0; padding:0; width:100%; height:100%; background:#0f172a; overflow:hidden; }}
    #sigma-container {{ width:100%; height:100%; }}
    #tooltip {{
      position:fixed; pointer-events:none; display:none;
      background:rgba(15,23,42,0.96); color:#e2e8f0;
      border:1px solid #334155; border-radius:6px;
      padding:8px 12px; font:12px/1.6 system-ui,sans-serif;
      max-width:300px; z-index:999; box-shadow:0 4px 16px rgba(0,0,0,.6);
    }}
    #panel {{
      position:fixed; left:10px; bottom:10px; display:none;
      background:rgba(15,23,42,0.97); color:#e2e8f0;
      border:1px solid #475569; border-radius:8px;
      padding:12px 14px; font:12px/1.6 system-ui,sans-serif;
      max-width:330px; min-width:220px; z-index:998;
      box-shadow:0 4px 24px rgba(0,0,0,.75);
    }}
    #panel-close {{ float:right; cursor:pointer; color:#64748b; margin:-2px -2px 4px 8px; font-size:15px; }}
    #panel-close:hover {{ color:#f1f5f9; }}
    #info {{
      position:fixed; top:10px; left:10px;
      background:rgba(15,23,42,0.85); color:#94a3b8;
      border:1px solid #1e293b; border-radius:6px;
      padding:8px 12px; font:11px/1.5 system-ui,sans-serif;
      pointer-events:none; z-index:100;
    }}
    #info b {{ color:#f1f5f9; font-size:12px; }}
    #legend {{
      position:fixed; top:10px; right:10px;
      background:rgba(15,23,42,0.92); color:#94a3b8;
      border:1px solid #1e293b; border-radius:6px;
      font:11px/1.5 system-ui,sans-serif;
      z-index:100; min-width:160px; max-width:240px;
    }}
    #legend-hdr {{
      padding:6px 10px; cursor:pointer; color:#f1f5f9; font-size:12px;
      border-bottom:1px solid #1e293b; user-select:none;
    }}
    #legend-body {{ max-height:50vh; overflow-y:auto; padding:3px 0; }}
    .leg-row {{
      display:flex; align-items:center; gap:7px;
      padding:3px 10px; white-space:nowrap; cursor:pointer;
      border-radius:4px; transition:background .12s;
    }}
    .leg-row:hover {{ background:rgba(255,255,255,0.07); }}
    .leg-row.leg-active {{ background:rgba(125,211,252,0.14); }}
    .leg-dot {{ width:9px; height:9px; border-radius:50%; flex-shrink:0; }}
    .leg-lbl {{ overflow:hidden; text-overflow:ellipsis; color:#cbd5e1; }}
  </style>
</head>
<body>
  <div id="sigma-container"></div>
  <div id="tooltip"></div>
  <div id="panel"></div>
  <div id="legend">
    <div id="legend-hdr"><b>Topic areas</b></div>
    <div id="legend-body"></div>
  </div>
  <div id="info">
    <b>Document Similarity Graph</b><br>
    {len(nodes)} documents &middot; {len(edges)} connections<br>
    UMAP positioned &middot; colour: broad topic<br>
    Scroll to zoom &middot; drag to pan &middot; click node to pin
  </div>
  <script>{graphology_js}</script>
  <script>{sigma_js}</script>
  <script>
  (function () {{
    var NODES = {nodes_json};
    var EDGES = {edges_json};

    var graph = new graphology.Graph({{type:'undirected', multi:false}});
    NODES.forEach(function (n) {{
      graph.addNode(n.id, {{
        x: n.x, y: n.y, size: n.size, color: n.color,
        label: n.label, _title: n.title, _mid: n.mid_topic,
        _broad: n.broad_topic, _broad_cluster: n.broad_cluster, _deg: n.degree,
      }});
    }});
    EDGES.forEach(function (e) {{
      try {{ graph.addEdge(e.source, e.target, {{color:'rgba(71,85,105,0.22)', size:0.4}}); }}
      catch(err) {{}}
    }});

    var renderer = new Sigma(graph, document.getElementById('sigma-container'), {{
      renderEdgeLabels: false, labelThreshold: 9, labelSize: 11,
      labelColor: {{color:'#94a3b8'}},
      defaultEdgeColor: 'rgba(71,85,105,0.22)',
      minCameraRatio: 0.03, maxCameraRatio: 40,
    }});

    var tooltip = document.getElementById('tooltip');
    var panel = document.getElementById('panel');
    var pinnedNode = null;
    var activeLegend = null;

    function esc(s) {{ return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }}

    function neighborSet(id) {{
      var s = new Set([id]);
      graph.neighbors(id).forEach(function(n){{ s.add(n); }});
      return s;
    }}

    var DIM_COLOR = '#1a2234';
    function applyReducers(keepSet) {{
      renderer.setSetting('nodeReducer', keepSet ? function(node, data) {{
        if (keepSet.has(node)) return data;
        return Object.assign({{}}, data, {{color:DIM_COLOR, size:Math.max(data.size*0.35,1)}});
      }} : null);
      renderer.setSetting('edgeReducer', keepSet ? function(edge, data) {{
        if (keepSet.has(graph.source(edge)) && keepSet.has(graph.target(edge))) return data;
        return Object.assign({{}}, data, {{hidden:true}});
      }} : null);
    }}

    function nodeHtml(id) {{
      var a = graph.getNodeAttributes(id);
      return '<b style="color:#f1f5f9">' + esc(a._title||id) + '</b>' +
        (a._mid ? '<br><em style="color:#7dd3fc">' + esc(a._mid) + '</em>' : '') +
        (a._broad ? '<br><span style="color:#a78bfa">' + esc(a._broad) + '</span>' : '') +
        '<br><span style="color:#475569">degree ' + a._deg + '</span>';
    }}

    function pinNode(id) {{
      pinnedNode = id;
      if (activeLegend !== null) {{
        activeLegend = null;
        document.querySelectorAll('.leg-row').forEach(function(r){{r.classList.remove('leg-active');}});
      }}
      panel.innerHTML = nodeHtml(id) + '<span id="panel-close" title="Unpin">\\u2715</span>';
      panel.style.display = 'block';
      document.getElementById('panel-close').addEventListener('click', unpin);
      applyReducers(neighborSet(id));
    }}

    function unpin() {{
      pinnedNode = null;
      panel.style.display = 'none';
      panel.innerHTML = '';
      applyReducers(null);
    }}

    function setLegendFilter(clusterId) {{
      if (activeLegend === clusterId) clusterId = null;
      activeLegend = clusterId;
      document.querySelectorAll('.leg-row').forEach(function(r) {{
        r.classList.toggle('leg-active', +r.dataset.cluster === clusterId);
      }});
      if (clusterId === null) {{ applyReducers(null); return; }}
      var s = new Set();
      graph.forEachNode(function(node, attrs) {{
        if (attrs._broad_cluster === clusterId) s.add(node);
      }});
      applyReducers(s);
    }}

    renderer.on('enterNode', function(e) {{
      var a = graph.getNodeAttributes(e.node);
      tooltip.innerHTML = nodeHtml(e.node);
      tooltip.style.display = 'block';
    }});
    renderer.on('leaveNode', function() {{ tooltip.style.display = 'none'; }});
    document.addEventListener('mousemove', function(ev) {{
      if (tooltip.style.display === 'block') {{
        tooltip.style.left = (ev.clientX + 14) + 'px';
        tooltip.style.top = Math.min(ev.clientY + 14, window.innerHeight - tooltip.offsetHeight - 8) + 'px';
      }}
    }});

    renderer.on('clickNode', function(e) {{
      tooltip.style.display = 'none';
      if (pinnedNode === e.node) unpin();
      else pinNode(e.node);
    }});
    renderer.on('clickStage', function() {{
      if (pinnedNode) unpin();
      else if (activeLegend !== null) setLegendFilter(null);
    }});
    document.addEventListener('keydown', function(ev) {{
      if (ev.key === 'Escape') {{ if (pinnedNode) unpin(); else if (activeLegend !== null) setLegendFilter(null); }}
    }});

    var topicMap = {{}};
    NODES.forEach(function(n) {{
      if (n.broad_cluster >= 0 && !(n.broad_cluster in topicMap)) {{
        topicMap[n.broad_cluster] = {{color:n.color, lbl:n.broad_topic || ('Topic '+n.broad_cluster)}};
      }}
    }});
    var legBody = document.getElementById('legend-body');
    Object.keys(topicMap).sort(function(a,b){{return +a - +b;}}).forEach(function(k) {{
      var t = topicMap[k];
      var row = document.createElement('div'); row.className = 'leg-row';
      row.dataset.cluster = k;
      row.innerHTML = '<div class="leg-dot" style="background:'+t.color+'"></div><div class="leg-lbl">'+t.lbl+'</div>';
      row.addEventListener('click', function() {{
        if (pinnedNode) unpin();
        setLegendFilter(+this.dataset.cluster);
      }});
      legBody.appendChild(row);
    }});
  }})();
  </script>
</body>
</html>"""


def run() -> int:
    print(f"\n{BOLD}EvidenceEU — Build Graph View{RESET}")
    print(f"  Target degree: {TARGET_DEGREE}")
    print(f"  Output       : {OUTPUT_DIR}")
    _hr()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with httpx.Client(timeout=60) as http:
        docs = fetch_documents(http)
        print(f"  Fetched {len(docs)} documents")

        texts: list[str] = []
        doc_ids: list[str] = []
        for doc in docs:
            text = doc.get("text") or doc.get("content", "")
            doc_id = doc.get("doc_id") or doc.get("id", "")
            if text and doc_id:
                texts.append(text)
                doc_ids.append(doc_id)

        if not texts:
            print(f"  {RED}ERROR: No documents with text content found. Aborting.{RESET}")
            return 1

        print(f"  Embedding {len(texts)} documents via {EMBEDDING_MODEL} ...")
        t0 = time.monotonic()
        embeddings = embed_documents(http, texts)
        print(f"  Embedded {len(embeddings)} docs  [{time.monotonic() - t0:.1f}s]")

        emb_arr = np.array(embeddings, dtype=np.float32)
        emb_norm = normalize(emb_arr, norm="l2").astype(np.float32)
        if np.any(np.isnan(emb_norm)):
            print(f"  {RED}ERROR: All embeddings produced zero vectors (CF AI Gateway may be down). Aborting.{RESET}")
            return 1

        print("\n-- UMAP 2D positioning --")
        umap_2d = compute_umap_2d(emb_norm)

        threshold = SIMILARITY_THRESHOLD
        if threshold <= 0.0:
            threshold = _auto_tune_threshold(emb_norm)
        print(f"\n-- Computing term signatures for hybrid similarity (alpha={HYBRID_ALPHA}) --")
        term_sigs = _compute_term_signatures(texts)
        print(f"\n-- Building similarity graph (threshold={threshold:.4f}) --")
        G = build_graph(emb_norm, doc_ids, threshold, term_sigs=term_sigs)

        labels: dict[str, dict[str, Any]] = {}
        try:
            raw = fetch_clusters(http)
            for doc_id in doc_ids:
                fine = raw.get("fine", {}).get(doc_id)
                mid = raw.get("mid", {}).get(doc_id)
                broad = raw.get("broad", {}).get(doc_id)
                if fine is not None:
                    labels[doc_id] = {
                        "fine_cluster": fine.get("cluster_id") if isinstance(fine, dict) else fine,
                        "mid_label": mid.get("cluster_label") if isinstance(mid, dict) else "",
                        "broad_cluster": broad.get("cluster_id") if isinstance(broad, dict) else broad,
                        "broad_label": broad.get("cluster_label") if isinstance(broad, dict) else "",
                    }
        except Exception:
            print(f"  {YELLOW}WARN{RESET} cluster fetch failed — node colours default")

        nodes, edges = build_node_data(G, docs, doc_ids, labels, umap_2d)

        graphology_js, sigma_js = _fetch_vendor_js(OUTPUT_DIR)
        html = generate_sigma_html(nodes, edges, graphology_js, sigma_js)

        out_path = OUTPUT_DIR / "index.html"
        out_path.write_text(html)
        print(f"  Written -> {out_path}  ({out_path.stat().st_size // 1024} KB)")

    _hr()
    print(f"  Nodes: {len(nodes)}  Edges: {len(edges)}")
    print(f"\n{GREEN}Done{RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
