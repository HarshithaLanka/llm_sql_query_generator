# Import uuid to create unique session IDs for each connected user.
import uuid

# Import psycopg2 to connect with PostgreSQL databases.
import psycopg2

# Create an in-memory dictionary to store user database connection details temporarily.
USER_DB_SESSIONS = {}

# Define a function to test and store a user's database connection.
def connect_user_database(db_config):
    # Create a unique session ID for this user connection.
    session_id = str(uuid.uuid4())

    # Try connecting to the user's PostgreSQL database.
    conn = psycopg2.connect(
        host=db_config.host,
        port=db_config.port,
        database=db_config.database,
        user=db_config.username,
        password=db_config.password,
        sslmode=db_config.sslmode
    )

    # Close the test connection after confirming it works.
    conn.close()

    # Store the user's database config temporarily using session_id.
    USER_DB_SESSIONS[session_id] = db_config

    # Return the generated session ID.
    return session_id

# Define a function to get database config by session_id.
def get_user_database_config(session_id):
    # Return the database config for the given session ID.
    return USER_DB_SESSIONS.get(session_id)