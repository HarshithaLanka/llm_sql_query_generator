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


# Define a function to extract table names, columns, data types, and foreign key relationships.
def extract_schema(db_config=None):
    # Open a connection to either default database or user's connected database.
    connection = create_connection(db_config)

    # Create a cursor object to run SQL queries.
    cursor = connection.cursor()

    # Run a metadata query to get all table names, column names, and data types.
    cursor.execute("""
        SELECT
            table_name,
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position;
    """)

    # Store all column metadata rows returned by PostgreSQL.
    column_rows = cursor.fetchall()

    # Create an empty dictionary to group columns by table name.
    schema = {}

    # Loop through each metadata row.
    for table_name, column_name, data_type in column_rows:
        # If this table is not already in the dictionary, create a new empty list.
        if table_name not in schema:
            # This list will store all columns for this table.
            schema[table_name] = []

        # Add the column name and data type into the table's column list.
        schema[table_name].append(f"{column_name} ({data_type})")

    # Run a metadata query to get all foreign key relationships.
    cursor.execute("""
        SELECT
            tc.table_name AS source_table,
            kcu.column_name AS source_column,
            ccu.table_name AS target_table,
            ccu.column_name AS target_column
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
            AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
            AND tc.table_schema = 'public'
        ORDER BY tc.table_name, kcu.column_name;
    """)

    # Store all foreign key relationship rows returned by PostgreSQL.
    foreign_key_rows = cursor.fetchall()

    # Close the cursor because metadata queries are finished.
    cursor.close()

    # Close the database connection because we no longer need it.
    connection.close()

    # Create an empty text variable that will be sent to the LLM.
    schema_text = ""

    # Add a heading for tables and columns.
    schema_text += "TABLES AND COLUMNS:\n"

    # Loop through each table and its column list.
    for table_name, columns in schema.items():
        # Add table name to schema text.
        schema_text += f"\nTable: {table_name}\n"

        # Add column names and data types to schema text.
        schema_text += f"Columns: {', '.join(columns)}\n"

    # Add a heading for table relationships.
    schema_text += "\nFOREIGN KEY RELATIONSHIPS:\n"

    # Check if PostgreSQL returned any foreign key rows.
    if foreign_key_rows:
        # Loop through each foreign key relationship.
        for source_table, source_column, target_table, target_column in foreign_key_rows:
            # Add relationship in readable format for the LLM.
            schema_text += (
                f"{source_table}.{source_column} "
                f"references {target_table}.{target_column}\n"
            )
    else:
        # If no relationships exist, clearly tell the LLM.
        schema_text += "No foreign key relationships found.\n"

    # Return final formatted schema text.
    return schema_text