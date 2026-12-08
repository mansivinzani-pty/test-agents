from .agents import AGENTS
from .llm import make_model


def ask(key: str, message: str) -> str:
    """Run one agent with a fresh model (gateway-backed when the agent has an NHT identity)."""
    return AGENTS[key].run_sync(message, model=make_model(key)).output
