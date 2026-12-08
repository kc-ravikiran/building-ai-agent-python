"""Sample data standing in for real systems (ticketing tool, knowledge base, service registry).

Replace these dictionaries with API or database calls when you connect real systems.
"""

TICKETS = {
    "INC-1042": {"status": "Open", "summary": "VPN disconnects every 10 minutes", "user": "Arun", "service": "vpn-gateway"},
    "INC-1043": {"status": "In progress", "summary": "Cannot log in to the billing portal", "user": "Meera", "service": "billing-api"},
    "INC-1044": {"status": "Resolved", "summary": "Outlook not syncing", "user": "Ravi", "service": "mail-sync"},
}

KNOWLEDGE_BASE = {
    "vpn": "VPN drops: update the VPN client to the latest version, then switch the protocol to IKEv2.",
    "login": "Login failures: reset the password in the self-service portal and clear the browser cache.",
    "outlook": "Outlook sync: remove and re-add the account, then rebuild the offline cache.",
    "printer": "Printer offline: restart the print spooler service and re-add the printer.",
}

SERVICES = {
    "vpn-gateway": "running",
    "billing-api": "degraded",
    "mail-sync": "running",
}
