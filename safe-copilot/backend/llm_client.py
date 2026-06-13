# Import os so we can read Ollama configuration from .env.
import os

# Import requests so we can call the Ollama API.
import requests

# Import load_dotenv so variables from .env are available.
from dotenv import load_dotenv

# Load values from the .env file.
load_dotenv()

# Define a function to send a prompt to Ollama and get SQL back.
def generate_sql_from_llm(prompt):
    # Read the Ollama API URL from .env.
    ollama_url = os.getenv("OLLAMA_URL")

    # Read the Ollama model name from .env.
    model_name = os.getenv("OLLAMA_MODEL")

    # Create the request body for Ollama.
    payload = {
        # Tell Ollama which local model to use.
        "model": model_name,

        # Send the complete prompt to the model.
        "prompt": prompt,

        # Disable streaming so we get one complete response.
        "stream": False
    }

    # Send a POST request to Ollama.
    response = requests.post(ollama_url, json=payload, timeout=120)

    # Raise an error if Ollama request failed.
    response.raise_for_status()

    # Convert Ollama response from JSON text into Python dictionary.
    data = response.json()

    # Return only the generated response text.
    return data.get("response", "")