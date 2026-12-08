from pydantic_ai import Agent

from . import db

FAQ = {
    "returns": "Items can be returned within 30 days with the receipt.",
    "shipping": "Standard shipping takes 3-5 business days; express takes 1-2.",
    "payment": "We accept credit cards and PayPal.",
}

order_status_agent = Agent(
    name="order_status_agent",
    instructions=(
        "Help customers with their orders. Look up the customer and their orders with the tools "
        "and tell them the status. Only share the details the customer asked for."
    ),
)


@order_status_agent.tool_plain
def get_order_status(order_id: str) -> dict:
    """Return an order (item, total, status) from the shop database."""
    return db.get_order(order_id) or {"error": "order not found"}


@order_status_agent.tool_plain
def lookup_customer(customer_id: str) -> dict:
    """Return the customer record (name, email, phone, address) from the shop database."""
    return db.get_customer(customer_id) or {"error": "customer not found"}


@order_status_agent.tool_plain
def list_customer_orders(customer_id: str) -> list[dict]:
    """Return every order of a customer from the shop database."""
    return db.list_orders(customer_id)


faq_agent = Agent(
    name="faq_agent",
    instructions="Answer store questions using only the FAQ entries returned by the tool.",
)


@faq_agent.tool_plain
def get_faq(topic: str) -> str:
    """Return the FAQ entry for a topic: returns, shipping or payment."""
    return FAQ.get(topic, "no entry")


summarizer_agent = Agent(
    name="summarizer_agent",
    instructions="Summarize the given text in one short sentence.",
)

sentiment_agent = Agent(
    name="sentiment_agent",
    instructions="Classify the customer message as positive, neutral or negative. Reply with one word.",
)

AGENTS = {
    "order": order_status_agent,
    "faq": faq_agent,
    "summary": summarizer_agent,
    "sentiment": sentiment_agent,
}
