import argparse
from . import generator, validator, report


def main():
    ap = argparse.ArgumentParser(prog="taskforge", description="Generate validated Harbor tasks from pallets/click")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="generate task packages")
    g.add_argument("--count", type=int, default=10)
    g.add_argument("--seed", type=int, default=42)
    g.add_argument("--max-candidates", type=int, default=80)
    sub.add_parser("validate", help="independently re-validate every task")
    sub.add_parser("report", help="write REPORT.md")
    a = sub.add_parser("all", help="generate + validate + report")
    a.add_argument("--count", type=int, default=10)
    a.add_argument("--seed", type=int, default=42)
    a.add_argument("--max-candidates", type=int, default=80)
    args = ap.parse_args()

    if args.cmd in ("generate", "all"):
        generator.generate(args.count, args.seed, args.max_candidates)
    if args.cmd in ("validate", "all"):
        validator.validate_all()
    if args.cmd in ("report", "all"):
        report.build_report()
        print("[report] wrote REPORT.md")


if __name__ == "__main__":
    main()
