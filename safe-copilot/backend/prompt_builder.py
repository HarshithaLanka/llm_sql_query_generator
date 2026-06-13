# Define a function that creates the final prompt for the LLM.
def build_sql_prompt(user_question, schema_text):
    # Create a detailed instruction prompt for the LLM.
    prompt = f"""
You are a PostgreSQL SQL generator.

Your task is to convert the user's English question into a safe PostgreSQL SELECT query.

Rules:
1. Use only the tables and columns provided in the schema.
2. Generate only one SQL query.
3. Generate only SELECT queries.
4. Do not generate DELETE, DROP, UPDATE, ALTER, TRUNCATE, INSERT, CREATE, GRANT, or REVOKE.
5. Do not explain the SQL.
6. Return only raw SQL without markdown formatting.
7. Make sure every table used in SELECT, WHERE, GROUP BY, ORDER BY, or HAVING is included in FROM or JOIN.
8. Use explicit JOIN syntax instead of comma-separated tables.
9. If a column stores percentages as values like 75, 82.5, or 91, then use 75 for 75 percent, not 0.75.
10. When the user says "below 75 percent", generate a condition like column < 75.
11. When the user says "above 80 percent", generate a condition like column > 80.
12. Use foreign key relationships from the schema to create correct JOIN conditions.
13. Prefer readable table aliases only if they make the SQL clear.

Database Schema:
{schema_text}

User Question:
{user_question}

SQL:
"""

    # Return the completed prompt.
    return prompt