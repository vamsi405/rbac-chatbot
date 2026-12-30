import json
import logging

from app import llm
from app.db import query_as
from app.tools import FUNCS, SPECS

log = logging.getLogger("chatbot")
MAX_STEPS = 4


def run_tool(user: dict, name: str, arguments: str):
    log.info("user=%s role=%s tool=%s", user["sub"], user["role"], name)
    try:
        return FUNCS[name](user, **json.loads(arguments))
    except Exception:
        log.exception("tool failed: %s", name)
        return {"error": "The tool call failed. Check the tool name and arguments."}


def answer(user: dict, message: str) -> str:
    own = query_as(user, "SELECT name FROM employees WHERE id = %s", (int(user["sub"]),))
    name = own[0][0] if own else "unknown"
    messages = [
        {
            "role": "system",
            "content": (
                f"You are a company assistant. The logged-in user is {name}. "
                "Use the tools to find facts and answer only from their results. "
                "If the results are empty or unrelated, say the information is "
                "not available to you."
            ),
        },
        {"role": "user", "content": message},
    ]
    for _ in range(MAX_STEPS):
        reply = llm.chat(messages, SPECS)
        if not reply.tool_calls:
            return reply.content or ""
        messages.append(reply.model_dump(exclude_none=True))
        for call in reply.tool_calls:
            result = run_tool(user, call.function.name, call.function.arguments)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result),
                }
            )
    return "I could not finish this request. Please ask a more specific question."
