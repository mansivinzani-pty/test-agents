import sys

from .agents import AGENTS
from .run import ask


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[1] not in AGENTS:
        sys.exit(f"usage: python -m support_agents <{'|'.join(AGENTS)}> <message>")
    print(ask(sys.argv[1], " ".join(sys.argv[2:])))


if __name__ == "__main__":
    main()
