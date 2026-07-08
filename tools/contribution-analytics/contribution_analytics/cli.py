# SPDX-License-Identifier: AGPL-3.0-or-later
"""Command-line interface.

Examples:
    python -m contribution_analytics serve
    python -m contribution_analytics report --format markdown --out report.md
    python -m contribution_analytics report --format json
"""

from __future__ import annotations

import argparse
import sys

from .config import Settings
from .exporters import to_csv, to_json, to_markdown
from .pipeline import generate_report
from .server import serve


def _cmd_serve(args: argparse.Namespace) -> int:
    settings = Settings.from_env()
    if args.host:
        settings.host = args.host
    if args.port:
        settings.port = args.port
    serve(settings)
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    settings = Settings.from_env()
    report = generate_report(settings)

    if args.format == "json":
        output = to_json(report)
    elif args.format == "csv":
        output = to_csv(report)
    else:
        output = to_markdown(report)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(output)
        print(f"Wrote {args.format} report to {args.out}", file=sys.stderr)
    else:
        print(output)

    for warning in report.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="contribution_analytics",
        description="EvidenceEU fair contribution analytics — GitHub + Notion + ClickUp.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    serve_p = sub.add_parser("serve", help="Run the web dashboard.")
    serve_p.add_argument("--host", default=None, help="Bind host (default 127.0.0.1).")
    serve_p.add_argument("--port", type=int, default=None, help="Bind port (default 8777).")
    serve_p.set_defaults(func=_cmd_serve)

    report_p = sub.add_parser("report", help="Generate a report to stdout or a file.")
    report_p.add_argument(
        "--format", choices=["markdown", "json", "csv"], default="markdown"
    )
    report_p.add_argument("--out", default=None, help="Write to a file instead of stdout.")
    report_p.set_defaults(func=_cmd_report)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
