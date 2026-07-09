#!/usr/bin/env python3
"""Generate architecture and tech-stack SVG diagrams for EvidenceEU.

Pure Python, zero dependencies. Produces deterministic, pixel-perfect SVGs
with navy blue background, white arrows, and consistent card styling.

Usage:
    python scripts/generate_diagrams.py
    # → assets/architecture.svg + assets/tech-stack.svg
"""

from __future__ import annotations

import html
import math
import sys
from pathlib import Path

# ── Palette ──────────────────────────────────────────────────────────────
BG = "#0d1b2a"  # dark navy background
CARD_FILL = "#1b3a5c"  # medium blue card fill
CARD_BORDER = "#ffffff"  # white card border
TEXT_WHITE = "#ffffff"  # card title text
TEXT_GREY = "#8899aa"  # card subtitle / row labels
ARROW_COLOR = "#ffffff"  # white arrows
TITLE_COLOR = "#ffffff"
SUBTITLE_COLOR = "#6b7d8e"

# ── Card geometry ────────────────────────────────────────────────────────
CARD_RX = 10  # corner radius
CARD_PAD_X = 18  # horizontal padding inside card
CARD_PAD_Y = 10  # vertical padding inside card
CARD_GAP = 16  # gap between cards in same row
CARD_HEIGHT = 52  # fixed card height
ARROW_HEAD_SIZE = 7  # arrowhead length
ARROW_STROKE = 2

# ── Font ─────────────────────────────────────────────────────────────────
FONT = "Inter, Segoe UI, Helvetica Neue, Arial, sans-serif"


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _text_width(text: str, font_size: int) -> float:
    """Approximate text width (monospace-ish approximation for layout)."""
    return len(text) * font_size * 0.58


def _card_width(title: str, subtitle: str, font_size: int = 13) -> float:
    tw = _text_width(title, font_size + 1)
    sw = _text_width(subtitle, font_size - 2) if subtitle else 0
    return max(tw, sw) + CARD_PAD_X * 2


def _svg_card(
    x: float, y: float, w: float, h: float, title: str, subtitle: str = ""
) -> str:
    """Render a single card as SVG group."""
    parts = [
        f'<g>',
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{CARD_RX}" '
        f'fill="{CARD_FILL}" stroke="{CARD_BORDER}" stroke-width="1.2"/>',
    ]
    if subtitle:
        parts.append(
            f'  <text x="{x + w / 2}" y="{y + h / 2 - 4}" '
            f'text-anchor="middle" fill="{TEXT_WHITE}" '
            f'font-family="{FONT}" font-size="13" font-weight="600">'
            f"{_esc(title)}</text>"
        )
        parts.append(
            f'  <text x="{x + w / 2}" y="{y + h / 2 + 12}" '
            f'text-anchor="middle" fill="{TEXT_GREY}" '
            f'font-family="{FONT}" font-size="10">'
            f"{_esc(subtitle)}</text>"
        )
    else:
        parts.append(
            f'  <text x="{x + w / 2}" y="{y + h / 2 + 4}" '
            f'text-anchor="middle" fill="{TEXT_WHITE}" '
            f'font-family="{FONT}" font-size="13" font-weight="600">'
            f"{_esc(title)}</text>"
        )
    parts.append("</g>")
    return "\n".join(parts)


def _arrow(
    x1: float, y1: float, x2: float, y2: float, label: str = ""
) -> str:
    """Render a white arrow from (x1,y1) to (x2,y2) with arrowhead."""
    dx = x2 - x1
    dy = y2 - y1
    length = math.sqrt(dx * dx + dy * dy)
    if length < 1:
        return ""
    ux, uy = dx / length, dy / length
    # Arrowhead
    ax = x2 - ux * ARROW_HEAD_SIZE
    ay = y2 - uy * ARROW_HEAD_SIZE
    px, py = -uy, ux  # perpendicular
    head = (
        f'<polygon points="{x2},{y2} '
        f'{ax + px * ARROW_HEAD_SIZE * 0.4},{ay + py * ARROW_HEAD_SIZE * 0.4} '
        f'{ax - px * ARROW_HEAD_SIZE * 0.4},{ay - py * ARROW_HEAD_SIZE * 0.4}" '
        f'fill="{ARROW_COLOR}"/>'
    )
    line = (
        f'<line x1="{x1}" y1="{y1}" x2="{ax}" y2="{ay}" '
        f'stroke="{ARROW_COLOR}" stroke-width="{ARROW_STROKE}"/>'
    )
    return f"{line}\n{head}"


def _arrow_right(
    x1: float, y1: float, x2: float, y2: float, label: str = ""
) -> str:
    return _arrow(x1, y1, x2, y2, label)


# ═══════════════════════════════════════════════════════════════════════
#  ARCHITECTURE DIAGRAM
# ═══════════════════════════════════════════════════════════════════════

def generate_architecture() -> str:
    """Architecture diagram with three clean columns, no arrow crossings.

    Layout (top to bottom):
      Row 1: Browser → Proxy Worker → API Worker → FastAPI  (request flow)
      Row 2: Tolgee · Matrix Protocol                        (browser side-cards)
      Rows 3-7: Three vertical columns under FastAPI:
        Left (x~400):   Not Diamond → AI Gateway → [Mistral | Apertus | m2m100]
        Center (x~800): D1 → Hindsight RAG → Turnstile
        Right (x~1340): Sentry → Datadog → New Relic → Laminar → Langfuse
    """
    W, H = 1600, 700
    svg_parts: list[str] = []

    def add(s: str) -> None:
        svg_parts.append(s)

    add(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

    # ── Row 1: Request Flow ──
    L1_Y = 40
    l1_cards = [
        ("Browser", "Next.js 15 · React 19"),
        ("Proxy Worker", "TypeScript · Cloudflare"),
        ("API Worker", "Python · Pyodide/WASM"),
        ("FastAPI", "Python 3.12 · REST API"),
    ]
    l1_pos: list[tuple[float, float, float]] = []
    cx = 80
    for title, sub in l1_cards:
        w = _card_width(title, sub)
        l1_pos.append((cx, L1_Y, w))
        add(_svg_card(cx, L1_Y, w, CARD_HEIGHT, title, sub))
        cx += w + CARD_GAP

    # L1 horizontal arrows
    for i in range(len(l1_pos) - 1):
        x1 = l1_pos[i][0] + l1_pos[i][2]
        x2 = l1_pos[i + 1][0]
        ym = L1_Y + CARD_HEIGHT / 2
        add(_arrow(x1, ym, x2, ym))

    # FastAPI coordinates
    fa_x, fa_w = l1_pos[-1][0], l1_pos[-1][2]
    fa_cx = fa_x + fa_w / 2
    fa_bot = L1_Y + CARD_HEIGHT

    # ── Row 2: Browser side-cards ──
    L2_Y = L1_Y + CARD_HEIGHT + 46
    browser_cx = l1_pos[0][0] + l1_pos[0][2] / 2

    tol_w = _card_width("Tolgee", "i18n · EN/DE/FR")
    tol_x = l1_pos[0][0] - 10
    add(_svg_card(tol_x, L2_Y, tol_w, CARD_HEIGHT, "Tolgee", "i18n · EN/DE/FR"))
    add(_arrow(browser_cx, fa_bot, tol_x + tol_w / 2, L2_Y))

    mat_w = _card_width("Matrix Protocol", "E2EE · Federated")
    mat_x = l1_pos[0][0] + l1_pos[0][2] + 30
    add(_svg_card(mat_x, L2_Y, mat_w, CARD_HEIGHT, "Matrix Protocol", "E2EE · Federated"))
    add(_arrow(browser_cx + 40, fa_bot, mat_x + mat_w / 2, L2_Y))

    # ── Three columns ──
    COL_Y = L2_Y + CARD_HEIGHT + 48
    COL_LEFT_CX = 400
    COL_CENTER_CX = 800
    COL_RIGHT_CX = 1340
    COL_GAP = 18

    # ── Left Column: AI Routing ──
    # Not Diamond
    nd_w = _card_width("Not Diamond", "Model Router")
    nd_x = COL_LEFT_CX - nd_w / 2
    add(_svg_card(nd_x, COL_Y, nd_w, CARD_HEIGHT, "Not Diamond", "Model Router"))
    add(_arrow(fa_cx, fa_bot, COL_LEFT_CX, COL_Y))

    # AI Gateway
    gw_w = _card_width("Cloudflare AI Gateway", "CI-enforced routing")
    gw_x = COL_LEFT_CX - gw_w / 2
    gw_y = COL_Y + CARD_HEIGHT + COL_GAP
    add(_svg_card(gw_x, gw_y, gw_w, CARD_HEIGHT, "Cloudflare AI Gateway", "CI-enforced routing"))
    add(_arrow(COL_LEFT_CX, COL_Y + CARD_HEIGHT, COL_LEFT_CX, gw_y))

    # Models row
    models_y = gw_y + CARD_HEIGHT + COL_GAP
    models = [
        ("Mistral Large", "Translation · France"),
        ("Apertus 8B", "RAG + Translation · Switzerland"),
        ("m2m100-1.2b", "Baseline Translation · Open-source"),
    ]
    m_total_w = sum(_card_width(t, s) for t, s in models) + CARD_GAP * (len(models) - 1)
    mx = COL_LEFT_CX - m_total_w / 2
    m_pos: list[tuple[float, float, float]] = []
    for title, sub in models:
        w = _card_width(title, sub)
        m_pos.append((mx, models_y, w))
        add(_svg_card(mx, models_y, w, CARD_HEIGHT, title, sub))
        mx += w + CARD_GAP

    # Arrow: AI Gateway → center of models
    m_cx = (m_pos[0][0] + m_pos[-1][0] + m_pos[-1][2]) / 2
    add(_arrow(COL_LEFT_CX, gw_y + CARD_HEIGHT, m_cx, models_y))

    # ── Center Column: Storage ──
    # D1
    d1_w = _card_width("Cloudflare D1", "SQLite · EU Data Residency")
    d1_x = COL_CENTER_CX - d1_w / 2
    add(_svg_card(d1_x, COL_Y, d1_w, CARD_HEIGHT, "Cloudflare D1", "SQLite · EU Data Residency"))
    add(_arrow(fa_cx, fa_bot, COL_CENTER_CX, COL_Y))

    # Hindsight RAG
    hr_w = _card_width("Hindsight RAG", "Vector Search · SSE Streaming")
    hr_x = COL_CENTER_CX - hr_w / 2
    hr_y = COL_Y + CARD_HEIGHT + COL_GAP
    add(_svg_card(hr_x, hr_y, hr_w, CARD_HEIGHT, "Hindsight RAG", "Vector Search · SSE Streaming"))
    add(_arrow(COL_CENTER_CX, COL_Y + CARD_HEIGHT, COL_CENTER_CX, hr_y))

    # Turnstile
    ts_w = _card_width("Cloudflare Turnstile", "Bot Protection")
    ts_x = COL_CENTER_CX - ts_w / 2
    ts_y = hr_y + CARD_HEIGHT + COL_GAP
    add(_svg_card(ts_x, ts_y, ts_w, CARD_HEIGHT, "Cloudflare Turnstile", "Bot Protection"))
    add(_arrow(COL_CENTER_CX, hr_y + CARD_HEIGHT, COL_CENTER_CX, ts_y))

    # ── Right Column: Observability ──
    obs_tools = [
        ("Sentry", "Errors"),
        ("Datadog", "Metrics + RUM"),
        ("New Relic", "Browser APM"),
        ("Laminar", "Pipeline Tracing"),
        ("Langfuse", "LLM Quality"),
    ]
    obs_pos: list[tuple[float, float, float]] = []
    for i, (title, sub) in enumerate(obs_tools):
        w = _card_width(title, sub)
        x = COL_RIGHT_CX - w / 2
        y = COL_Y + i * (CARD_HEIGHT + COL_GAP)
        obs_pos.append((x, y, w))
        add(_svg_card(x, y, w, CARD_HEIGHT, title, sub))

    # Arrow: FastAPI → Sentry (top of observability)
    add(_arrow(fa_cx, fa_bot, COL_RIGHT_CX, COL_Y))

    # Internal flow arrows in observability column
    for i in range(len(obs_pos) - 1):
        x1 = obs_pos[i][0] + obs_pos[i][2] / 2
        y1 = obs_pos[i][1] + CARD_HEIGHT
        x2 = obs_pos[i + 1][0] + obs_pos[i + 1][2] / 2
        y2 = obs_pos[i + 1][1]
        add(_arrow(x1, y1, x2, y2))

    inner = "\n".join(svg_parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}">\n{inner}\n</svg>'
    )


# ═══════════════════════════════════════════════════════════════════════
#  TECH STACK DIAGRAM
# ═══════════════════════════════════════════════════════════════════════

def generate_tech_stack() -> str:
    W, H = 1600, 720
    svg_parts: list[str] = []

    def add(s: str) -> None:
        svg_parts.append(s)

    add(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

    # Rows definition: [(title, subtitle), ...]
    rows: list[list[tuple[str, str]]] = [
        [
            ("Next.js 15", "React 19 · App Router"),
            ("TypeScript 5", "Type-safe frontend"),
            ("Tailwind CSS", "Utility-first styling"),
            ("Bun 1.3", "7× faster installs"),
            ("Turborepo", "Monorepo build"),
            ("Storybook 8", "Component explorer"),
            ("Playwright", "E2E testing"),
            ("Vitest", "Unit testing"),
        ],
        [
            ("Python 3.12", "Pyodide/WASM runtime"),
            ("FastAPI 0.111", "Async REST API"),
            ("uv", "Fast Python deps"),
            ("BAML", "Type-safe LLM gen"),
            ("Hindsight", "RAG pipeline"),
        ],
        [
            ("Mistral Large", "Translation · France"),
            ("Apertus 8B", "RAG + Translation · Switzerland"),
            ("m2m100-1.2b", "Baseline · Open-source"),
            ("Not Diamond", "Model Router"),
        ],
        [
            ("Cloudflare D1", "SQLite · EU residency"),
            ("Cloudflare R2", "Object storage"),
            ("Cloudflare KV", "Key-value cache"),
        ],
        [
            ("Cloudflare Workers", "Edge compute"),
            ("Cloudflare Pages", "Static hosting"),
            ("Cloudflare AI Gateway", "LLM routing"),
            ("Cloudflare Turnstile", "Bot protection"),
            ("Docker", "Local dev stack"),
            ("GitHub Actions", "CI/CD pipeline"),
        ],
        [
            ("Sentry", "Error tracking"),
            ("Datadog", "Metrics + RUM"),
            ("New Relic", "Browser APM"),
            ("Laminar", "Pipeline tracing"),
            ("Langfuse", "LLM quality"),
            ("BrowserStack", "Cross-browser E2E"),
        ],
        [
            ("Pytest", "Backend tests"),
            ("Vitest", "Frontend tests"),
            ("Playwright", "E2E tests"),
            ("Ruff", "Python linter"),
            ("ESLint", "JS/TS linter"),
            ("Chromatic", "Visual regression"),
            ("Locust + k6", "Load testing"),
        ],
        [
            ("Tolgee", "i18n · EN/DE/FR"),
        ],
    ]

    content_x = 40
    row_start_y = 30
    row_height = CARD_HEIGHT + 8
    row_gap = 14

    row_centers: list[float] = []  # y-center of each row for arrows

    for row_idx, cards in enumerate(rows):
        ry = row_start_y + row_idx * (row_height + row_gap)
        row_centers.append(ry + row_height / 2)

        # Cards
        cx = content_x
        card_positions: list[tuple[float, float, float]] = []
        for title, sub in cards:
            w = _card_width(title, sub, font_size=12)
            if cx + w > W - 40:
                break  # overflow protection
            card_positions.append((cx, ry, w))
            add(_svg_card(cx, ry, w, row_height, title, sub))
            cx += w + CARD_GAP

        # Horizontal connecting lines between cards in same row (subtle)
        for i in range(len(card_positions) - 1):
            x1 = card_positions[i][0] + card_positions[i][2]
            y1 = ry + row_height / 2
            x2 = card_positions[i + 1][0]
            y2 = ry + row_height / 2
            add(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="{ARROW_COLOR}" stroke-width="1" opacity="0.3"/>'
            )

    # Vertical arrows between consecutive rows
    for i in range(len(rows) - 1):
        y1 = row_centers[i] + row_height / 2
        y2 = row_centers[i + 1] - row_height / 2
        # Draw a few arrows spread across the row width
        arrow_xs = [content_x + 100, content_x + 400, content_x + 700]
        for ax in arrow_xs:
            add(_arrow(ax, y1, ax, y2))

    inner = "\n".join(svg_parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}">\n{inner}\n</svg>'
    )


# ═══════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════

def main() -> None:
    repo = Path(__file__).resolve().parent.parent
    assets = repo / "assets"
    assets.mkdir(exist_ok=True)

    arch_path = assets / "architecture.svg"
    arch_path.write_text(generate_architecture(), encoding="utf-8")
    print(f"✓ {arch_path.relative_to(repo)}")

    ts_path = assets / "tech-stack.svg"
    ts_path.write_text(generate_tech_stack(), encoding="utf-8")
    print(f"✓ {ts_path.relative_to(repo)}")

    # Generate PNGs via Playwright Chromium (pixel-perfect font rendering)
    import subprocess
    script = Path(__file__).parent / "svg-to-png.js"
    if script.exists():
        result = subprocess.run(
            ["node", str(script), str(arch_path), str(ts_path)],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 0:
            print(result.stdout.strip())
        else:
            print(f"  PNG conversion failed: {result.stderr.strip()}")
            print("  Run manually: node scripts/svg-to-png.js assets/*.svg")
    else:
        print("  (svg-to-png.js not found — run: node scripts/svg-to-png.js assets/*.svg)")

    print("\nOpen in browser: file:///" + str(arch_path.resolve()))


if __name__ == "__main__":
    main()
