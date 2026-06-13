# Import os so we can read values from the environment.
import os

# Import load_dotenv so Python can load variables from the .env file.
from dotenv import load_dotenv

# Import psycopg2 so Python can connect to PostgreSQL.
import psycopg2

# Load all variables written inside the .env file.
load_dotenv()

# Define a function that creates and returns a PostgreSQL connection.
def get_db_connection():
    # Create a connection to the PostgreSQL database using .env values.
    connection = psycopg2.connect(
        # Read database host from .env file.
        host=os.getenv("DB_HOST"),

        # Read database port from .env file.
        port=os.getenv("DB_PORT"),

        # Read database name from .env file.
        dbname=os.getenv("DB_NAME"),

        # Read database username from .env file.
        user=os.getenv("DB_USER"),

        # Read database password from .env file.
        password=os.getenv("DB_PASSWORD")
    )

    # Return the database connection so other files can use it.
    return connection