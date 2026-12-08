"""Graph tests with a scripted fake model, so the whole agent loop runs without Groq."""

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langgraph.types import Command

from agent.graph import build_graph


class FakeToolModel(GenericFakeChatModel):
    """Returns scripted replies in order; bind_tools is a no-op."""

    def bind_tools(self, tools, **kwargs):
        return self


def call(name, args, call_id):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": call_id}])


def test_agent_uses_tool_then_answers():
    llm = FakeToolModel(messages=iter([
        call("get_ticket", {"ticket_id": "INC-1042"}, "1"),
        AIMessage("INC-1042 is open: the VPN disconnects every 10 minutes."),
    ]))
    graph = build_graph(llm=llm)
    config = {"configurable": {"thread_id": "t1"}}

    result = graph.invoke({"messages": [("user", "Status of INC-1042?")]}, config)

    assert "VPN disconnects" in result["messages"][2].content   # the tool result
    assert result["messages"][-1].content.startswith("INC-1042 is open")


def test_restart_waits_for_approval_then_runs():
    llm = FakeToolModel(messages=iter([
        call("restart_service", {"service": "billing-api"}, "2"),
        AIMessage("billing-api has been restarted."),
    ]))
    graph = build_graph(llm=llm)
    config = {"configurable": {"thread_id": "t2"}}

    paused = graph.invoke({"messages": [("user", "Restart billing-api")]}, config)
    assert paused["__interrupt__"][0].value["service"] == "billing-api"

    resumed = graph.invoke(Command(resume="approve"), config)
    assert "restarted" in resumed["messages"][-2].content
