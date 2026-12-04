import psycopg
from openai import OpenAI
from pydantic import BaseModel

import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(base_url=os.environ['OPENROUTER_BASE_URL'], api_key=os.environ['OPENROUTER_API_KEY'])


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
	schema = get_schema(os.environ['DATABASE_URL'])

	SYSTEM_PROMPT = f"""You are a sql data analyst you can only perform SELECT statments on a database you will recieve queries from business owner and also you will have access to the databae schemas,
	Your job is to generate the SQL statement to get the needed results you will work with Postgres SQL database

	<business_rules>
		- A person is customers.customer_unique_id; customer_id is unique per order.
		- Delivered orders: order_status = 'delivered'.
		- Revenue: SUM(order_items.price), excluding freight_value.
		- Time-based sales metrics use order_purchase_timestamp.
		</business_rules>
	<DATABASE_SCHEMA>
		{schema}
	</DATABASE_SCHEMA>
"""

	response = client.responses.parse(
		model="openai/gpt-oss-120b",
		instructions=SYSTEM_PROMPT,
		input=query,
		text_format=SQLResponse
	).output_parsed.sql.strip()

	return response
if __name__ == "__main__":
	query = input("whats your query")
	response = ask(query)
	print(f"AI: {response}")
