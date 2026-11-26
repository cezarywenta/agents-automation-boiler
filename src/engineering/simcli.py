import argparse
import json
from pathlib import Path
from engineering.simulator import Scenario, Simulation, suite


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline agentic SDLC simulator")
    parser.add_argument("--scenario", choices=[s.value for s in Scenario], default="happy")
    parser.add_argument("--approve", action="store_true")
    parser.add_argument("--suite", type=Path, help="Write all scenario evidence to this directory")
    args = parser.parse_args()
    result = suite(args.suite) if args.suite else Simulation(Scenario(args.scenario), args.approve).run()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
