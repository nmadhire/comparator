from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .config import load_config
from .bq import fetch_all_tables
from .compare import compare_table
from .report import render_console, write_markdown


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Compare two orders across BigQuery tables")
    p.add_argument("order_old", help="Order number from legacy system")
    p.add_argument("order_new", help="Order number from new system")
    p.add_argument("-c", "--config", default="config.yaml", help="Path to YAML config (default: config.yaml)")
    p.add_argument("-m", "--markdown", help="Optional path to write Markdown report")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    config_path = args.config
    if not Path(config_path).exists():
        print(f"Config file not found: {config_path}", file=sys.stderr)
        return 2

    app_cfg = load_config(config_path)

    # Validate auth env for BigQuery
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        print(
            "Warning: GOOGLE_APPLICATION_CREDENTIALS is not set. Ensure you've authenticated via gcloud or set credentials.",
            file=sys.stderr,
        )

    data = fetch_all_tables(app_cfg, args.order_old, args.order_new)

    diffs = []
    for tbl_cfg in app_cfg.tables:
        part = data.get(tbl_cfg.name, {"old": [], "new": []})
        diffs.append(compare_table(tbl_cfg, part["old"], part["new"]))

    render_console(diffs)

    if args.markdown:
        md = write_markdown(diffs)
        Path(args.markdown).write_text(md, encoding="utf-8")
        print(f"Markdown report written to {args.markdown}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
