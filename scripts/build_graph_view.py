#!/usr/bin/env python3

from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

import httpx
import networkx as nx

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
DRY_RUN: bool = os.getenv("DRY_RUN", "").lower() in ("1", "true", "yes")
SIMILARITY_THRESHOLD: float = float(os.getenv("SIM_THRESHOLD", "0.75"))
OUTPUT_DIR = Path(__file__).parent.parent / "frontend" / "public" / "graph"


def _hr() -> None:
    print("-" * 72)


CLUSTER_COLOURS = [
    "#e41a1c",
    "#377eb8",
    "#4daf4a",
    "#984ea3",
    "#ff7f00",
    "#a65628",
    "#f781bf",
    "#999999",
    "#66c2a5",
    "#fc8d62",
    "#8da0cb",
    "#e78ac3",
    "#a6d854",
    "#ffd92f",
    "#e5c494",
    "#1b9e77",
    "#d95f02",
    "#7570b3",
    "#e7298a",
    "#66a61e",
    "#e6ab02",
    "#a6761d",
    "#666666",
]


def _cluster_colour(cluster_id: int) -> str:
    if cluster_id < 0:
        return "#475569"
    return CLUSTER_COLOURS[cluster_id % len(CLUSTER_COLOURS)]


def fetch_documents(http: httpx.Client) -> list[dict[str, Any]]:
    resp = http.get(f"{D1_API_URL}/api/v1/documents/", timeout=30)
    resp.raise_for_status()
    return resp.json().get("documents", resp.json())


def fetch_clusters(http: httpx.Client) -> dict[str, dict[str, Any]]:
    resp = http.get(f"{D1_API_URL}/api/v1/clusters/", timeout=30)
    resp.raise_for_status()
    return resp.json() if isinstance(resp.json(), dict) else {}


def embed_documents(http: httpx.Client, texts: list[str]) -> list[list[float]]:
    url = (
        os.getenv(
            "CF_AI_GATEWAY_URL",
            "https://gateway.ai.cloudflare.com/v1/9f26393d5ba4186296b36e2af8714b1c/evidence-eu-gateway",
        )
        + "/huggingface/@cf/google/embeddinggemma-300m"
    )

    all_embeddings: list[list[float]] = []
    for text in texts:
        try:
            resp = http.post(url, json={"input": text[:4096]}, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            vec = data.get("data", [{}])[0].get("embedding") or data.get("embedding")
            if vec:
                all_embeddings.append(vec)
            else:
                all_embeddings.append([0.0] * 768)
        except Exception:
            all_embeddings.append([0.0] * 768)
    return all_embeddings


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def build_graph(docs: list[dict[str, Any]], embeddings: list[list[float]]) -> nx.Graph:
    G = nx.Graph()
    doc_ids: list[str] = []
    for doc in docs:
        doc_id = doc.get("doc_id") or doc.get("id", "")
        title = doc.get("regulation_id") or doc.get("title", doc_id)
        if not doc_id:
            continue
        doc_ids.append(doc_id)
        G.add_node(doc_id, title=title)

    for i in range(len(doc_ids)):
        for j in range(i + 1, len(doc_ids)):
            if i < len(embeddings) and j < len(embeddings):
                sim = cosine_similarity(embeddings[i], embeddings[j])
                if sim >= SIMILARITY_THRESHOLD:
                    G.add_edge(doc_ids[i], doc_ids[j], weight=round(sim, 4))

    print(
        f"  Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges, threshold={SIMILARITY_THRESHOLD}"
    )
    return G


def generate_sigma_html(G: nx.Graph, docs: list[dict[str, Any]]) -> str:
    doc_map: dict[str, dict[str, Any]] = {}
    for doc in docs:
        doc_id = doc.get("doc_id") or doc.get("id", "")
        doc_map[doc_id] = doc

    degrees = dict(G.degree())
    max_deg = max(degrees.values()) if degrees else 1

    nodes: list[dict[str, Any]] = []
    for node_id in G.nodes():
        title = doc_map.get(node_id, {}).get("regulation_id") or node_id
        broad_cluster = doc_map.get(node_id, {}).get("topic_area", -1)
        if isinstance(broad_cluster, str):
            cluster_id = abs(hash(broad_cluster)) % len(CLUSTER_COLOURS)
        else:
            cluster_id = int(broad_cluster) if broad_cluster >= 0 else -1
        deg = degrees.get(node_id, 0)
        size = round(3.0 + (deg / max_deg) * 12.0, 2)

        nodes.append(
            {
                "id": node_id,
                "label": str(title)[:50],
                "title": str(title),
                "size": size,
                "color": _cluster_colour(cluster_id),
                "broad_cluster": cluster_id,
                "degree": deg,
            }
        )

    edges: list[dict[str, Any]] = [
        {"source": u, "target": v, "weight": round(float(d.get("weight", 1.0)), 4)}
        for u, v, d in G.edges(data=True)
    ]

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
      z-index:100; min-width:160px;
    }}
    #legend-hdr {{
      padding:6px 10px; cursor:pointer; color:#f1f5f9; font-size:12px;
      border-bottom:1px solid #1e293b;
      user-select:none;
    }}
    #legend-body {{ max-height:50vh; overflow-y:auto; padding:3px 0; }}
    .leg-row {{
      display:flex; align-items:center; gap:7px;
      padding:3px 10px; white-space:nowrap;
    }}
    .leg-dot {{ width:9px; height:9px; border-radius:50%; flex-shrink:0; }}
    .leg-lbl {{ overflow:hidden; text-overflow:ellipsis; color:#cbd5e1; font-size:11px; }}
  </style>
</head>
<body>
  <div id="sigma-container"></div>
  <div id="tooltip"></div>
  <div id="legend">
    <div id="legend-hdr"><b>Topic areas</b></div>
    <div id="legend-body"></div>
  </div>
  <div id="info">
    <b>Document Similarity Graph</b><br>
    {len(nodes)} documents &middot; {len(edges)} connections<br>
    Scroll to zoom &middot; hover for details
  </div>
  <script src="https://cdn.jsdelivr.net/npm/graphology@0.25.3/dist/graphology.umd.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/sigma@2.4.0/build/sigma.min.js"></script>
  <script>
  (function () {{
    var NODES = {nodes_json};
    var EDGES = {edges_json};
    var graph = new graphology.Graph({{type:'undirected', multi:false}});
    NODES.forEach(function (n) {{
      graph.addNode(n.id, {{x: Math.random()*100-50, y: Math.random()*100-50, size: n.size, color: n.color, label: n.label, _title: n.title, _broad: n.broad_cluster, _deg: n.degree}});
    }});
    EDGES.forEach(function (e) {{ try {{ graph.addEdge(e.source, e.target, {{color:'rgba(71,85,105,0.22)', size:0.4}}); }} catch(err) {{}} }});

    new Sigma(graph, document.getElementById('sigma-container'), {{
      renderEdgeLabels: false, labelThreshold: 9, labelSize: 11,
      labelColor: {{color:'#94a3b8'}},
      defaultEdgeColor: 'rgba(71,85,105,0.22)',
      minCameraRatio: 0.03, maxCameraRatio: 40,
    }});

    var tooltip = document.getElementById('tooltip');
    function esc(s) {{ return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }}
    sigma.getMouseCaptor().on('mousemove', function(e) {{
      var node = sigma.getMouseCaptor().getNode(e);
      if (node) {{
        var a = graph.getNodeAttributes(node);
        tooltip.innerHTML = '<b style="color:#f1f5f9">'+esc(a._title||node)+'</b>';
        tooltip.style.display = 'block';
      }} else {{
        tooltip.style.display = 'none';
      }}
    }});

    var topicMap = {{}};
    NODES.forEach(function (n) {{
      if (n.broad_cluster >= 0 && !(n.broad_cluster in topicMap)) {{
        topicMap[n.broad_cluster] = {{color: n.color, lbl: 'Topic '+n.broad_cluster}};
      }}
    }});
    var legBody = document.getElementById('legend-body');
    Object.keys(topicMap).sort(function(a,b){{return +a - +b;}}).forEach(function(k) {{
      var t = topicMap[k];
      var row = document.createElement('div'); row.className = 'leg-row';
      row.innerHTML = '<div class="leg-dot" style="background:'+t.color+'"></div><div class="leg-lbl">'+t.lbl+'</div>';
      legBody.appendChild(row);
    }});
  }})();
  </script>
</body>
</html>"""


def run() -> int:
    print(f"\n{BOLD}EvidenceEU — Build Graph View{RESET}")
    print(f"  Threshold: {SIMILARITY_THRESHOLD}")
    print(f"  Output   : {OUTPUT_DIR}")
    _hr()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with httpx.Client(timeout=60) as http:
        docs = fetch_documents(http)
        print(f"  Fetched {len(docs)} documents")

        texts = []
        for doc in docs:
            text = doc.get("text") or doc.get("content", "")
            if text:
                texts.append(text)

        print(f"  Embedding {len(texts)} documents ...")
        t0 = time.monotonic()
        embeddings = embed_documents(http, texts)
        print(f"  Embedded {len(embeddings)} docs  [{time.monotonic() - t0:.1f}s]")

        G = build_graph(docs, embeddings)

        html = generate_sigma_html(G, docs)
        out_path = OUTPUT_DIR / "index.html"
        out_path.write_text(html)
        print(f"  Written → {out_path}  ({out_path.stat().st_size // 1024} KB)")

    print(f"\n{GREEN}Done{RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
