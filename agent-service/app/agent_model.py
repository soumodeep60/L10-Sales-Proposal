"""Day 3 · the model behind the agent.

MODE=mock (default): a deterministic planner that behaves like a tool-calling model, so every learner
                     sees the same run and nothing needs keys. If projects/<id>/tools.py defines
                     mock_plan(), that is used; otherwise the generic plan below.
MODE=live:           your LLM from .env (Azure OpenAI or any OpenAI-compatible endpoint) with bind_tools().
"""
import json
import re
import uuid

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from . import config

SYSTEM_PROMPT = (
    "You are the {name}. {summary} Use the tools to check facts; never invent numbers or ids. "
    "Call read-only tools first. Call {risky} only when the evidence shows it is needed, once, with a short reason. "
    "Finish with a 2-line answer for the {analyst}."
)
ID_PATTERN = re.compile(r"\b[A-Z]{2,5}-?\d{2,6}\b")


def results_so_far(messages) -> dict:
    """Latest parsed result of each tool, by tool name."""
    out = {}
    for m in messages:
        if isinstance(m, ToolMessage):
            try:
                out[m.name] = json.loads(m.content)
            except (TypeError, json.JSONDecodeError):
                out[m.name] = {"ok": False, "raw": str(m.content)}
    return out


def call(name: str, args: dict) -> AIMessage:
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"call_{uuid.uuid4().hex[:8]}",
                                              "type": "tool_call"}],
                     usage_metadata={"input_tokens": 420, "output_tokens": 30, "total_tokens": 450})


def say(text: str) -> AIMessage:
    return AIMessage(content=text, usage_metadata={"input_tokens": 600, "output_tokens": 60, "total_tokens": 660})


def _fill_args(tool, question: str, done: dict) -> dict:
    """Fill a tool's required fields from the question and earlier results (mock mode only)."""
    fields = tool.args_schema.model_json_schema().get("properties", {})
    ids = ID_PATTERN.findall(question.upper())
    first_hit = next((r["results"][0]["id"] for r in done.values() if r.get("results")), None)
    args = {}
    for name in fields:
        if "id" in name or name in ("target", "record"):
            args[name] = ids[0] if ids else (first_hit or "UNKNOWN")
        elif name == "reason":
            evidence = next((r.get("finding") for r in done.values() if r.get("finding")), question)
            args[name] = f"Agent finding: {evidence}"[:280]
        else:
            args[name] = question
    return args


class MockToolCallingModel:
    def __init__(self, tools, risky: str, plan=None):
        self.tools, self.risky, self.plan = tools, risky, plan

    def invoke(self, messages) -> AIMessage:
        question = next((m.content for m in messages if isinstance(m, HumanMessage)), "")
        done = results_so_far(messages)
        if self.plan:                                     # project-specific plan from projects/<id>/tools.py
            step = self.plan(question, done)
            return call(*step) if isinstance(step, tuple) else say(step)
        for tool in self.tools:                           # generic plan: every read tool once, in order
            if tool.name != self.risky and tool.name not in done:
                return call(tool.name, _fill_args(tool, question, done))
        needs = any(r.get("needs_action") for r in done.values())
        if needs and self.risky not in done:
            risky_tool = next(t for t in self.tools if t.name == self.risky)
            return call(self.risky, _fill_args(risky_tool, question, done))
        if self.risky in done:
            r = done[self.risky]
            if r.get("ok"):
                return say(f"Done: {self.risky.replace('_', ' ')} recorded as {r.get('action_id')} after manager approval.")
            return say(f"No action taken: {r.get('message', 'the manager rejected it')}.")
        finding = next((r.get("finding") for r in done.values() if r.get("finding")), "no issue found")
        return say(f"Checked with {len(done)} tools: {finding}. No write action needed.")


def get_model(tools, risky: str, plan=None):
    if config.MODE != "live":
        return MockToolCallingModel(tools, risky, plan)
    foundry_endpoint = config.AZURE_FOUNDRY_ENDPOINT
    if foundry_endpoint and ("services.ai.azure.com" in foundry_endpoint or "/openai/v1" in foundry_endpoint):
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(base_url=foundry_endpoint, api_key=config.AZURE_FOUNDRY_API_KEY,
                         model=config.LLM_MODEL, temperature=0)
    elif config.AZURE_OPENAI_ENDPOINT:
        from langchain_openai import AzureChatOpenAI        # pip install langchain-openai
        llm = AzureChatOpenAI(azure_endpoint=config.AZURE_OPENAI_ENDPOINT, api_key=config.AZURE_OPENAI_API_KEY,
                              api_version=config.AZURE_OPENAI_API_VERSION, azure_deployment=config.LLM_MODEL,
                              temperature=0)
    else:
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY, model=config.LLM_MODEL,
                         temperature=0)
    return llm.bind_tools(tools)
