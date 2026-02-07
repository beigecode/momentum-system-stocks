from __future__ import annotations

import argparse
import json
import sys

from app.service import resolve_data_source, run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Momentum breakout scanner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="Run full pipeline")
    scan.add_argument("--source", choices=["auto", "mock", "alpha_vantage", "stooq"], default="auto")
    scan.add_argument("--symbols", nargs="*", default=None)
    scan.add_argument("--api-key", default=None)
    scan.add_argument("--equity", type=float, default=100_000)
    scan.add_argument("--limit", type=int, default=260)

    return parser


def run_scan(args: argparse.Namespace) -> int:
    try:
        source_name, data_source = resolve_data_source(args.source, api_key=args.api_key)
        result = run_pipeline(
            data_source=data_source,
            source_name=source_name,
            symbols=args.symbols,
            equity=args.equity,
            limit=args.limit,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result.to_dict(), indent=2, default=str))
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "scan":
        return run_scan(args)

    parser.error("unsupported command")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
