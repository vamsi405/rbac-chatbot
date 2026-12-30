from app.db import query_as
from app.llm import embed


def get_leave_balance(user: dict, name: str) -> list:
    rows = query_as(
        user,
        "SELECT name, department, leave_balance FROM employees WHERE name ILIKE %s",
        (f"%{name}%",),
    )
    return [{"name": n, "department": d, "leave_balance": b} for n, d, b in rows]


def search_docs(user: dict, question: str) -> list:
    rows = query_as(
        user,
        "SELECT source, content FROM doc_chunks"
        " ORDER BY embedding <=> %s::vector LIMIT 4",
        (embed(question, "search_query"),),
    )
    return [{"source": s, "content": c} for s, c in rows]


FUNCS = {"get_leave_balance": get_leave_balance, "search_docs": search_docs}


def _spec(name: str, description: str, arg: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {arg: {"type": "string"}},
                "required": [arg],
            },
        },
    }


SPECS = [
    _spec("get_leave_balance", "Look up an employee's leave balance by name", "name"),
    _spec("search_docs", "Search company policies and documents", "question"),
]
