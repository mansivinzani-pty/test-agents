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

- **Default (direct Gemini):** Set `GEMINI_API_KEY`; the model is `AGENT_MODEL` (default `google:gemini-3.8-flash`).
  Use fake data only: prompts and tool results are sent to Gemini.
- **Gateway via `nht.ini` (recommended — `protegrity-agent-sdk`):** Create `nht.ini` (see `nht.ini.example`) with
  `[nht]` (`gateway_url`, `ca_bundle`) and `[agent.<key>]` (`config`, `key`) sections for `order`, `faq`, `summary`,
  and `sentiment`. Never commit identity or key files.
  - **`GATEWAY_PROTOCOL`** (default: `anthropic`): Set to `openai` if your AI Gateway upstream uses OpenAI-compatible
    `/chat/completions` (for example Google Gemini `https://generativelanguage.googleapis.com/v1beta/openai` or OpenAI),
    or leave as `anthropic` for Anthropic `/v1/messages`. Sending the wrong protocol returns `403 Receiver principal rejected`
    (e.g. `POST /v1/messages is not a registered operation of 'google'`).
  - **`GATEWAY_MODEL`**: Model name forwarded to the gateway (defaults to `gemini-2.5-flash` when
    `GATEWAY_PROTOCOL=openai`, or `claude-haiku-4-5` when `GATEWAY_PROTOCOL=anthropic`).
- **Gateway via legacy `AGENT_IDENTITY_<KEY>`:** If no `nht.ini` profile matches `<key>`, `llm.py` falls back to
  `AGENT_IDENTITY_<KEY>` / `AGENT_KEY_FILE_<KEY>` (`AgentRuntime`, Anthropic protocol).

```bash
uv sync
uv run pytest
GEMINI_API_KEY=... uv run python -m support_agents order "Where is order A100?"
```

Gateway mode needs `protegrity-agent-sdk`. Install it into the environment, then run with `--no-sync` so `uv` keeps it:

```bash
uv pip install <path-to-sdk>

# OpenAI-compatible AI Gateway (e.g. Google Gemini upstream):
GATEWAY_PROTOCOL=openai GATEWAY_MODEL=gemini-3.5-flash-lite \
  uv run --no-sync python -m support_agents order "Where is order A100?"

# Anthropic AI Gateway upstream:
GATEWAY_PROTOCOL=anthropic GATEWAY_MODEL=claude-haiku-4-5 \
  uv run --no-sync python -m support_agents order "Where is order A100?"
```

On Windows PowerShell:

```powershell
$env:GATEWAY_PROTOCOL = "openai"
$env:GATEWAY_MODEL = "gemini-3.5-flash-lite"
.\.venv\Scripts\python.exe -m support_agents order "Where is order A100?"
```
