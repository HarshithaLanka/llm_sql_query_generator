# Import re, which helps us search and replace text patterns.
import re

# Define a function to clean SQL returned by the LLM.
def clean_sql(raw_output):
    # Remove leading and trailing spaces from the LLM output.
    sql = raw_output.strip()

    # Remove markdown SQL code block opening if the LLM returns ```sql.
    sql = sql.replace("```sql", "")

    # Remove markdown generic code block opening if the LLM returns ```.
    sql = sql.replace("```", "")

    # Remove leading and trailing spaces again after removing markdown.
    sql = sql.strip()

    # Search for the first SELECT statement in the output.
    match = re.search(r"SELECT[\s\S]*", sql, re.IGNORECASE)

    # If a SELECT statement is found, keep only that part.
    if match:
        # Store only the SQL starting from SELECT.
        sql = match.group(0)

    # If SQL contains multiple semicolons, keep only the first statement.
    if ";" in sql:
        # Split the SQL by semicolon and keep the first SQL statement.
        sql = sql.split(";")[0] + ";"

    # Return cleaned SQL.
    return sql.strip()