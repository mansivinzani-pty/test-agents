"""Model factory. An agent with an identity file calls the LLM through the configured gateway; otherwise Gemini.

For each agent KEY (order, faq, summary, sentiment) set AGENT_IDENTITY_<KEY> to its identity file, and optionally
AGENT_KEY_FILE_<KEY> to its private key. Build a new model per run so that the access token is renewed.
"""

import os

from pydantic_ai.models import Model

from .config import MODEL


def has_nht_profile(key: str) -> bool:
    try:
        from protegrity_agent_sdk import nht

        cfg = nht.load_config()
        cfg.agent(key)
        return True
    except Exception:
        return False


def make_model(key: str) -> Model | str:
    if has_nht_profile(key):
        from protegrity_agent_sdk import nht

        if os.environ.get("GATEWAY_PROTOCOL", "anthropic").lower() == "openai":
            from openai import AsyncOpenAI
            from pydantic_ai.models.openai import OpenAIChatModel
            from pydantic_ai.providers.openai import OpenAIProvider

            client = AsyncOpenAI(**nht.openai_client_kwargs(async_client=True), max_retries=0)
            return OpenAIChatModel(
                os.environ.get("GATEWAY_MODEL", "gemini-2.5-flash"),
                provider=OpenAIProvider(openai_client=client),
            )

        from anthropic import AsyncAnthropic
        from pydantic_ai.models.anthropic import AnthropicModel
        from pydantic_ai.providers.anthropic import AnthropicProvider

        client = AsyncAnthropic(**nht.anthropic_client_kwargs(async_client=True), max_retries=0)
        return AnthropicModel(
            os.environ.get("GATEWAY_MODEL", "claude-haiku-4-5"),
            provider=AnthropicProvider(anthropic_client=client),
        )

    identity = os.environ.get(f"AGENT_IDENTITY_{key.upper()}")
    if not identity:
        return MODEL

    from anthropic import AsyncAnthropic
    from pty_agent_sdk import AgentRuntime
    from pydantic_ai.models.anthropic import AnthropicModel
    from pydantic_ai.providers.anthropic import AnthropicProvider

    runtime = AgentRuntime.load(identity, os.environ.get(f"AGENT_KEY_FILE_{key.upper()}"))
    client = AsyncAnthropic(**runtime.anthropic_kwargs(), max_retries=0)
    return AnthropicModel(os.environ.get("GATEWAY_MODEL", "claude-haiku-4-5"), provider=AnthropicProvider(anthropic_client=client))
