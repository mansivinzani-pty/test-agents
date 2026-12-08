# support-desk-agents

Four small Pydantic AI agents for a web-shop support desk. Push this folder to the **root** of a Git repository.

| Agent | Key | What it does | Tools |
|---|---|---|---|
| `order_status_agent` | `order` | Tells a customer where their order is | `get_order_status`, `lookup_customer`, `list_customer_orders` |
| `faq_agent` | `faq` | Answers returns, shipping and payment questions | `get_faq` |
| `summarizer_agent` | `summary` | Summarizes a message in one sentence | none |
| `sentiment_agent` | `sentiment` | Labels a message positive, neutral or negative | none |

All four are in `src/support_agents/agents.py`. `llm.py` picks the model and `run.py` runs an agent.

## Customer database

`db.py` is the shop's SQLite database (`shop.db`, or the path in `SUPPORT_DB`). It is created and seeded on first
use with three fake customers (name, email, phone, address) and four orders. The order agent reads it through its
tools.

## Models

- **Default:** Gemini. Set `GEMINI_API_KEY`; the model is `AGENT_MODEL` (default `google:gemini-3.8-flash`).
  Use fake data only: prompts and tool results are sent to Gemini.
- **Gateway:** when `AGENT_IDENTITY_<KEY>` is set for an agent, its LLM calls go through the configured gateway
  (install the SDK into the environment, see below). The gateway uses Claude (`GATEWAY_MODEL`). Never commit
  identity or key files.

```bash
uv sync
uv run pytest
GEMINI_API_KEY=... uv run python -m support_agents order "Where is order A100?"
```

Gateway mode needs the SDK, which is not on PyPI. Install it into the environment from your copy, then run with
`--no-sync` so that `uv` keeps it:

```bash
uv pip install <path-to-sdk>
uv run --no-sync python -m support_agents order "Where is order A100?"
```
