from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agent import AdvisorAgent
from .catalog import load_catalog


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SmartPlan AI command-line demo")
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--target", default="CAP401")
    parser.add_argument("--completed", nargs="*", default=["PRG101", "MAT101"])
    parser.add_argument("--attendance", type=float, default=0.78)
    parser.add_argument("--sleep", type=float, default=6.0)
    parser.add_argument("--missed", type=int, default=2)
    parser.add_argument("--credits", type=int, default=21)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    agent = AdvisorAgent(load_catalog(args.catalog))
    decision = agent.decide(
        attendance_rate=args.attendance,
        sleep_hours=args.sleep,
        missed_assignments=args.missed,
        credits=args.credits,
        completed=set(args.completed),
        target=args.target,
    )
    print(
        json.dumps(
            {
                "risk_probability": round(decision.risk.probability, 4),
                "risk_level": decision.risk.level,
                "learning_path": list(decision.learning_path.ordered_courses) if decision.learning_path else [],
                "next_action": decision.next_action,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
