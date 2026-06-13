# Import json to safely convert special database values if needed.
import json

# Import Decimal to handle PostgreSQL numeric values.
from decimal import Decimal

# Import date and datetime to handle PostgreSQL date/time values.
from datetime import date, datetime

# Import psycopg2 to connect to PostgreSQL using user-provided database details.
import psycopg2

# Import the default database connection function from database.py.
from database import get_db_connection


# Define a helper function to create a database connection.
def create_connection(db_config=None):
    # If db_config is not provided, use your default local/project database.
    if db_config is None:
        # Return default database connection from database.py.
        return get_db_connection()

    # If db_config is provided, connect to the user's database.
    return psycopg2.connect(
        # Use user's database host.
        host=db_config.host,

        # Use user's database port.
        port=db_config.port,

        # Use user's database name.
        database=db_config.database,

        # Use user's database username.
        user=db_config.username,

        # Use user's database password.
        password=db_config.password,

        # Use SSL mode, useful for cloud databases like Neon or Supabase.
        sslmode=db_config.sslmode
    )


# Define a helper function to convert database values into JSON-safe values.
def make_json_safe(value):
    # If value is Decimal, convert it to float.
    if isinstance(value, Decimal):
        # Return decimal value as float so FastAPI can send it as JSON.
        return float(value)

    # If value is date or datetime, convert it to string.
    if isinstance(value, (date, datetime)):
        # Return date/time as ISO formatted string.
        return value.isoformat()

    # Return all normal values without changing them.
    return value


# Define a function to execute safe SQL queries.
def execute_query(sql, db_config=None):
    # Open a database connection to either default database or user's connected database.
    connection = create_connection(db_config)

    # Create a cursor to run SQL commands.
    cursor = connection.cursor()

    # Execute the safe SQL query.
    cursor.execute(sql)

    # Get column names from the cursor description.
    column_names = [desc[0] for desc in cursor.description]

    # Fetch all result rows.
    rows = cursor.fetchall()

    # Create an empty list to store final result dictionaries.
    results = []

    # Loop through every row returned by PostgreSQL.
    for row in rows:
        # Create an empty dictionary for one result row.
        row_dict = {}

        # Loop through column names and row values together.
        for column_name, value in zip(column_names, row):
            # Add JSON-safe value to the row dictionary.
            row_dict[column_name] = make_json_safe(value)

        # Add the dictionary row to final results.
        results.append(row_dict)

    # Close the cursor.
    cursor.close()

    # Close the database connection.
    connection.close()

    # Return results as list of dictionaries.
    return results