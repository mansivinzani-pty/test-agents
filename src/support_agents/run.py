from .agents import AGENTS
from .llm import has_nht_profile, make_model


def ask(key: str, message: str) -> str:
    """Run one agent with a fresh model (gateway-backed via nht.ini or AGENT_IDENTITY_<KEY>)."""
    if has_nht_profile(key):
        from protegrity_agent_sdk import nht

        @nht.agent(key)
        def _run() -> str:
            return AGENTS[key].run_sync(message, model=make_model(key)).output

        return _run()
    return AGENTS[key].run_sync(message, model=make_model(key)).output
