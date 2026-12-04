import psycopg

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

if __name__ == "__main__":
	import os
	from dotenv import load_dotenv
	load_dotenv()
	print(get_schema(os.environ['DATABASE_URL']))
