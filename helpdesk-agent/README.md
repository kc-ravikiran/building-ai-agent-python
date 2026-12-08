# IT Helpdesk Agent — a single-agent system with LangGraph and Groq

A small, production-shaped AI agent that answers IT helpdesk questions. It looks up tickets,
searches a knowledge base, checks service status, and restarts services **only after a human approves**.

Built for Day 2 of *Building AI Agents with Python*.

## Folder structure

```
helpdesk-agent/
├── agent/
│   ├── __init__.py     # exposes build_graph
│   ├── config.py       # settings from .env, creates the Groq model
│   ├── data.py         # sample tickets, knowledge base, services (swap for real systems)
│   ├── tools.py        # the agent's tools; restart_service pauses for approval
│   ├── prompts.py      # system prompt
│   └── graph.py        # the LangGraph agent: agent node, tool node, tools_condition
├── tests/
│   ├── test_tools.py   # tool tests, no LLM needed
│   └── test_graph.py   # full agent loop with a scripted fake model, no API key needed
├── main.py             # terminal chat with memory and human approval
├── requirements.txt
├── pytest.ini
├── .env.example        # copy to .env and add your Groq key
└── .gitignore          # keeps .env out of git
```

## How it works

```
START ──► agent ──(tool calls?)──► tools ──┐
            ▲                               │
            └───────────────────────────────┘
          (no tool calls) ──► END
```

- **agent**: the Groq LLM, with the tools bound, decides the next step.
- **tools**: `ToolNode` runs the requested tools and adds the results to the conversation.
- **tools_condition**: routes to `tools` if the model asked for one, otherwise ends.
- **Memory**: an `InMemorySaver` checkpointer keeps each conversation by `thread_id`.
- **Human in the loop**: `restart_service` calls `interrupt()`, so the graph pauses until you approve or reject.
- **Guardrails**: step limit (`MAX_STEPS`), tool errors returned to the model, retries on the LLM node.

## Setup

Python 3.10 or newer.

```bash
cd helpdesk-agent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # Windows: copy .env.example .env
# then edit .env and set GROQ_API_KEY (get one at https://console.groq.com/keys)
```

## Run

```bash
python main.py                   # start a new conversation
python main.py --thread arun     # name the conversation
python main.py --graph           # print the graph as a Mermaid diagram (paste into mermaid.live)
pytest                           # run the tests (no API key needed)
```

### Things to try

```
You: What is the status of INC-1043?
You: The VPN keeps dropping. Any fix?
You: Is billing-api healthy?
You: Restart billing-api            <- you will be asked to approve
You: What was my first question?    <- memory within the thread
```

## Change the model

Set `GROQ_MODEL` in `.env` to any tool-capable Groq model, for example `openai/gpt-oss-20b`
for faster, cheaper replies. Groq's model list changes over time: check https://console.groq.com/docs/models.

## Extend it

- **Add a tool**: write a function with `@tool` in `agent/tools.py` and add it to `TOOLS`.
- **Connect real systems**: replace the dictionaries in `agent/data.py` with API or database calls.
- **Durable memory**: pass a SQLite or Postgres checkpointer to `build_graph(checkpointer=...)`.
- **Web API**: call `build_graph()` once and invoke it from a FastAPI endpoint, one `thread_id` per user.
