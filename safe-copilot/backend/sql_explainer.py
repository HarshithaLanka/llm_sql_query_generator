# Import os so we can read values from the .env file.
import os

# Import requests so we can send API requests to Ollama.
import requests

# Import load_dotenv so Python can load environment variables from the .env file.
from dotenv import load_dotenv

# Load all environment variables from the .env file.
load_dotenv()


# Define a function that explains generated SQL in simple English.
def explain_sql(sql):
    # Read the Ollama API URL from the .env file.
    ollama_url = os.getenv("OLLAMA_URL")

    # Read the Ollama model name from the .env file.
    model_name = os.getenv("OLLAMA_MODEL")

    # Create a simple prompt asking the LLM to explain the SQL.
    prompt = f"""
Explain the following PostgreSQL query in simple English.

Rules:
1. Use only 1 or 2 sentences.
2. Explain what data the query retrieves.
3. Do not mention unnecessary technical details.

SQL:
{sql}

Explanation:
"""

    # Create the request body for Ollama.
    payload = {
        # Tell Ollama which model to use.
        "model": model_name,

        # Send the explanation prompt to the model.
        "prompt": prompt,

        # Disable streaming so the backend receives one full response.
        "stream": False
    }

    # Send the request to Ollama and wait up to 120 seconds.
    response = requests.post(ollama_url, json=payload, timeout=120)

    # Raise an error if Ollama returns an HTTP error.
    response.raise_for_status()

    # Convert the Ollama response into a Python dictionary.
    data = response.json()

    # Return the explanation text from the response.
    return data.get("response", "").strip()