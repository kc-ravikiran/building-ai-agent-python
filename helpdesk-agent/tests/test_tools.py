"""Tool tests: plain functions, no LLM and no API key needed."""

from agent.tools import get_service_status, get_ticket, search_kb


def test_get_ticket_found():
    assert "VPN disconnects" in get_ticket.invoke({"ticket_id": "INC-1042"})


def test_get_ticket_missing():
    assert "No ticket found" in get_ticket.invoke({"ticket_id": "INC-9999"})


def test_search_kb_matches_keyword():
    assert "IKEv2" in search_kb.invoke({"query": "vpn keeps dropping"})


def test_service_status():
    assert "billing-api" in get_service_status.invoke({"service": "billing-api"})
