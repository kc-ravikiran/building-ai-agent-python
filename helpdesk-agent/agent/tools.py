"""Tools the agent can call. The docstring and type hints of each tool become the schema the model sees."""

from langchain_core.tools import tool
from langgraph.types import interrupt

from agent.data import KNOWLEDGE_BASE, SERVICES, TICKETS


@tool
def get_ticket(ticket_id: str) -> str:
    """Get the status, summary, reporting user and affected service of an IT ticket, by ID such as INC-1042."""
    ticket = TICKETS.get(ticket_id.strip().upper())
    if ticket is None:
        return f"No ticket found with ID {ticket_id}."
    return (
        f"{ticket_id.upper()}: {ticket['status']} | {ticket['summary']} | "
        f"reported by {ticket['user']} | service: {ticket['service']}"
    )


@tool
def search_kb(query: str) -> str:
    """Search the IT knowledge base for a known fix. Use short keywords such as 'vpn', 'login' or 'printer'."""
    words = query.lower().split()
    hits = [fix for topic, fix in KNOWLEDGE_BASE.items() if any(topic in w or w in topic for w in words)]
    return "\n".join(hits) if hits else "No knowledge-base article found for that query."


@tool
def get_service_status(service: str) -> str:
    """Check whether a service (for example 'billing-api' or 'vpn-gateway') is running, degraded or down."""
    status = SERVICES.get(service.strip().lower())
    return f"{service}: {status}" if status else f"Unknown service '{service}'."


@tool
def restart_service(service: str) -> str:
    """Restart a production service. This needs human approval before it runs."""
    name = service.strip().lower()
    if name not in SERVICES:
        return f"Unknown service '{service}'. Nothing was restarted."

    # Pause the graph here. The value passed to Command(resume=...) comes back as `decision`.
    decision = interrupt({"action": "restart_service", "service": name})

    if str(decision).lower() not in {"approve", "approved", "yes", "y"}:
        return f"Restart of {name} was rejected by a human approver. Nothing was changed."

    SERVICES[name] = "running"
    return f"{name} was restarted and is now running."


TOOLS = [get_ticket, search_kb, get_service_status, restart_service]
