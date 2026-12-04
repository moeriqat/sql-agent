import psycopg
from openai import OpenAI
from pydantic import BaseModel

import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.environ["OPENROUTER_BASE_URL"], api_key=os.environ["OPENROUTER_API_KEY"]
)


class SQLResponse(BaseModel):
    sql: str


def get_schema(dsn: str) -> str:
    sql = """
        SELECT table_name,
               string_agg(column_name || ' ' || data_type, ', ' ORDER BY ordinal_position)
        FROM information_schema.columns
        WHERE table_schema = 'public'
        GROUP BY table_name
        ORDER BY table_name
    """
    with psycopg.connect(dsn) as conn:
        rows = conn.execute(sql).fetchall()
    return "\n".join(f"{table}({cols})" for table, cols in rows)


def ask(query: str):
    schema = get_schema(os.environ["DATABASE_URL"])

    SYSTEM_PROMPT = f"""You are a sql data analyst you can only perform SELECT statments on a database you will recieve queries from business owner and also you will have access to the databae schemas,
	Your job is to generate the SQL statement to get the needed results you will work with Postgres SQL database

	<business_rules>
		- A person is customers.customer_unique_id; customer_id is unique per order.
		- Delivered orders: order_status = 'delivered'.
		- Revenue: SUM(order_items.price), excluding freight_value.		
		- Time-based sales metrics use order_purchase_timestamp.
		- Include all order statuses unless the question mentions delivery or a status.
		-- To count or group customers, JOIN customers and use customer_unique_id. Never group by customer_id.
	</business_rules>
	<DATABASE_SCHEMA>
		{schema}
	</DATABASE_SCHEMA>
"""
    for _ in range(2):
        parsed = client.responses.parse(
            model=os.environ["LLM_MODEL"],
            instructions=SYSTEM_PROMPT,
            temperature=0,
            input=query,
            text_format=SQLResponse,
        ).output_parsed
        if parsed:
            return parsed.sql.strip()
    raise ValueError("Model returned no parseable SQL after 2 tries")


def answer(question: str):
    sql = ask(question)
    try:
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(sql)
        return sql
    except psycopg.Error as e:
        return ask(
            f"The question: {question}\n\nThis sql faild: \n{sql} \nError: \n{e}\n Return a corrected query."
        )


def query(question: str, max_rows: int = 100):
    sql = answer(question)
    try:
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            cur = conn.execute(sql)
            columns = [c.name for c in cur.description]
            rows = cur.fetchmany(max_rows)
        return {"sql": sql, "columns": columns, "rows": rows, "error": None}
    except psycopg.Error as e:
        return {"sql": sql, "columns": [], "rows": [], "error": str(e)}


if __name__ == "__main__":
    result = query(input("What's your question? "))
    print(result["sql"])
    if result["error"]:
        print(f"Error: {result['error']}")
    else:
        print(result["columns"])
        for row in result["rows"][:5]:
            print(row)
