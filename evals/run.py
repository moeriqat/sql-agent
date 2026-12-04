import json
import os
from decimal import Decimal

import psycopg

from app.agent import answer
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "evals/questions.jsonl"

ORDERED = {11, 14, 16, 30}  # ranking questions: row order matters

ORDERED = {11, 14, 16, 30, 104}
def normalize(value):
    if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
        return round(float(value), 2)
    return value


def run_sql(sql):
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        return [tuple(normalize(v) for v in row) for row in conn.execute(sql).fetchall()]


passed = total = 0
with open(PATH) as f:
    for line in f:
        if not line.strip():
            continue
        q = json.loads(line)
        total += 1
        expected = run_sql(q["sql"])
        sql, error = None, None
        try:
            sql = answer(q["question"])
            actual = run_sql(sql)
            if q["id"] not in ORDERED:
                expected, actual = sorted(expected, key=repr), sorted(actual, key=repr)
            ok = actual == expected
        except Exception as e:
            ok, error = False, e
        passed += ok
        print(f"{q['id']:>2} {q['difficulty']:<6} {'PASS' if ok else 'FAIL'}")
        if not ok:
            print(f"   {error or ''}\n   {sql}")

print(f"\nScore: {passed}/{total}")
