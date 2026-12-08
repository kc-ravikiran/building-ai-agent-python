"""The agent graph: START -> agent -> (tools -> agent)* -> END.

    agent  : the LLM decides whether to answer or call a tool
    tools  : ToolNode runs the requested tools and adds their results to the conversation
    tools_condition routes to "tools" when the model asked for a tool, otherwise to END
"""

from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import RetryPolicy

from agent.prompts import SYSTEM_PROMPT
from agent.tools import TOOLS


def build_graph(llm=None, checkpointer=None):
    """Build and compile the helpdesk agent.

    llm:          any LangChain chat model that supports tool calling (defaults to Groq).
    checkpointer: where conversation state is saved (defaults to in-memory).
    """
    if llm is None:
        from agent.config import get_llm

        llm = get_llm()
    llm_with_tools = llm.bind_tools(TOOLS)

    def agent_node(state: MessagesState):
        reply = llm_with_tools.invoke([SystemMessage(SYSTEM_PROMPT)] + state["messages"])
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node, retry_policy=RetryPolicy(max_attempts=3))
    builder.add_node("tools", ToolNode(TOOLS, handle_tool_errors=True))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")

    return builder.compile(checkpointer=checkpointer or InMemorySaver())
