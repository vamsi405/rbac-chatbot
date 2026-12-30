"""Checks row-level security without calling any model. Needs a seeded database.

Run: pytest -q
"""
import pytest

from app.db import pool, query_as

ASHA = {"sub": "1", "role": "employee", "dept": "data"}
KIRAN = {"sub": "3", "role": "manager", "dept": "data"}
MEENA = {"sub": "4", "role": "hr", "dept": "hr"}


@pytest.fixture(scope="module", autouse=True)
def database():
    pool.open(wait=True)
    yield
    pool.close()


def names(user):
    return {r[0] for r in query_as(user, "SELECT name FROM employees WHERE id > %s", (0,))}


def sources(user):
    return {r[0] for r in query_as(user, "SELECT source FROM doc_chunks WHERE id > %s", (0,))}


def test_employee_sees_only_self():
    assert names(ASHA) == {"Asha"}
    assert sources(ASHA) == {"leave_policy.md"}


def test_manager_sees_own_department():
    assert names(KIRAN) == {"Asha", "Ravi", "Kiran"}
    assert sources(KIRAN) == {"leave_policy.md", "manager_guide.md"}


def test_hr_sees_everything():
    assert names(MEENA) == {"Asha", "Ravi", "Kiran", "Meena", "John"}
    assert "salary_bands.md" in sources(MEENA)


def test_no_identity_left_on_pooled_connection():
    query_as(MEENA, "SELECT 1 WHERE %s", (True,))
    with pool.connection() as conn:
        assert conn.execute("SELECT count(*) FROM employees").fetchone()[0] == 0
