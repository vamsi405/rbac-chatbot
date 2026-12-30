"""Load demo users, employees and documents. Run: python -m scripts.seed"""
import os
from pathlib import Path

import bcrypt
import psycopg
from dotenv import load_dotenv

from app.llm import embed

load_dotenv()
ROOT = Path(__file__).resolve().parent.parent
DEMO_PASSWORD = "demo123"  # demo only

USERS = [
    (1, "asha", "Asha", "employee", "data", 12),
    (2, "ravi", "Ravi", "employee", "data", 8),
    (3, "kiran", "Kiran", "manager", "data", 10),
    (4, "meena", "Meena", "hr", "hr", 15),
    (5, "john", "John", "employee", "sales", 6),
]

# Which roles may read each file in data/docs
DOC_ROLES = {
    "leave_policy.md": ["employee", "manager", "hr"],
    "manager_guide.md": ["manager", "hr"],
    "salary_bands.md": ["hr"],
}


def chunks(text: str) -> list[str]:
    return [part.strip() for part in text.split("\n\n") if part.strip()]


def main() -> None:
    with psycopg.connect(os.environ["ADMIN_DSN"]) as conn:
        conn.execute("TRUNCATE doc_chunks, employees, app_users")
        for uid, username, name, role, dept, leave in USERS:
            hashed = bcrypt.hashpw(DEMO_PASSWORD.encode(), bcrypt.gensalt()).decode()
            conn.execute(
                "INSERT INTO app_users VALUES (%s,%s,%s,%s,%s)",
                (uid, username, hashed, role, dept),
            )
            conn.execute(
                "INSERT INTO employees VALUES (%s,%s,%s,%s)", (uid, name, dept, leave)
            )
        for filename, roles in DOC_ROLES.items():
            for chunk in chunks((ROOT / "data" / "docs" / filename).read_text()):
                conn.execute(
                    "INSERT INTO doc_chunks (source, content, allowed_roles, embedding)"
                    " VALUES (%s,%s,%s,%s::vector)",
                    (filename, chunk, roles, embed(chunk, "search_document")),
                )
    print("Seeded users and documents.")


if __name__ == "__main__":
    main()
