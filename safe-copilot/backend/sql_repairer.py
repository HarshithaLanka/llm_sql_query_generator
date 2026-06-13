# Import os so we can read environment variables from the .env file.
import os

# Import requests so we can send API requests to Ollama.
import requests

# Import load_dotenv so Python can load values from the .env file.
from dotenv import load_dotenv

# Load all environment variables from the .env file.
load_dotenv()


# Define a function to repair failed SQL using the LLM.
def repair_sql_with_error(user_question, failed_sql, error_message, schema_text):
    # Read Ollama API URL from the .env file.
    ollama_url = os.getenv("OLLAMA_URL")

    # Read Ollama model name from the .env file.
    model_name = os.getenv("OLLAMA_MODEL")

    # Create a repair prompt for the LLM.
    prompt = f"""
You are a PostgreSQL SQL repair assistant.

The previous SQL query failed when executed on PostgreSQL.

Your task:
Fix the SQL query using the database schema and the PostgreSQL error message.

Rules:
1. Return only one corrected PostgreSQL SELECT query.
2. Use only the tables and columns from the schema.
3. Do not generate DELETE, DROP, UPDATE, ALTER, TRUNCATE, INSERT, CREATE, GRANT, or REVOKE.
4. Do not explain anything.
5. Do not use markdown code blocks.
6. Make sure all referenced tables are included in FROM or JOIN clauses.

Database Schema:
{schema_text}

User Question:
{user_question}

Failed SQL:
{failed_sql}

PostgreSQL Error:
{error_message}

Corrected SQL:
"""

    # Create the request body for Ollama.
    payload = {
        # Tell Ollama which local model to use.
        "model": model_name,

        # Send the repair prompt to the model.
        "prompt": prompt,

        # Disable streaming so we receive one complete response.
        "stream": False
    }

    # Send the repair request to Ollama.
    response = requests.post(ollama_url, json=payload, timeout=120)

    # Raise an error if Ollama request fails.
    response.raise_for_status()

    # Convert Ollama response into a Python dictionary.
    data = response.json()

    # Return the repaired SQL text from Ollama response.
    return data.get("response", "").strip()