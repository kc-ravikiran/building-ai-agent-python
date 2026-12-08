"""Chat with the IT helpdesk agent in the terminal.

Usage:
    python main.py                 # new conversation
    python main.py --thread arun   # continue a named conversation (memory is per thread)
    python main.py --graph         # print the graph as a Mermaid diagram and exit
"""

import argparse
import uuid

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError
from langgraph.types import Command

from agent.config import GROQ_MODEL, MAX_STEPS
from agent.graph import build_graph


def show_steps(messages, start: int) -> None:
    """Print the tool calls and tool results made during this turn."""
    for msg in messages[start:]:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                print(f"  [tool call] {call['name']}({call['args']})")
        elif isinstance(msg, ToolMessage):
            print(f"  [tool result] {msg.content}")


def run_turn(graph, config, payload) -> None:
    """Run one user turn, handling any human-approval pauses."""
    before = len(graph.get_state(config).values.get("messages", []))
    result = graph.invoke(payload, config)

    # The graph pauses at interrupt() and returns what needs approval.
    while result.get("__interrupt__"):
        request = result["__interrupt__"][0].value
        answer = input(f"\n  APPROVAL NEEDED: {request['action']} on '{request['service']}'. Approve? [y/N] ")
        decision = "approve" if answer.strip().lower() in {"y", "yes"} else "reject"
        result = graph.invoke(Command(resume=decision), config)

    show_steps(result["messages"], before)
    print(f"\nAgent: {result['messages'][-1].content}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="IT helpdesk agent (LangGraph + Groq)")
    parser.add_argument("--thread", default=None, help="conversation ID; reuse it to continue a conversation")
    parser.add_argument("--graph", action="store_true", help="print the graph as Mermaid and exit")
    args = parser.parse_args()

    graph = build_graph()

    if args.graph:
        print(graph.get_graph().draw_mermaid())
        return

    thread_id = args.thread or str(uuid.uuid4())[:8]
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": MAX_STEPS}

    print(f"IT helpdesk agent · model: {GROQ_MODEL} · thread: {thread_id}")
    print("Try: 'What is the status of INC-1043?' or 'Restart billing-api'. Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        try:
            run_turn(graph, config, {"messages": [("user", question)]})
        except GraphRecursionError:
            print(f"\nAgent: I stopped after {MAX_STEPS} steps without an answer. Please rephrase.\n")


if __name__ == "__main__":
    main()
