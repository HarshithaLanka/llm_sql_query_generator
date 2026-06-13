# Import sqlparse to inspect SQL statements.
import sqlparse

# Define a list of dangerous SQL keywords that must be blocked.
DANGEROUS_KEYWORDS = [
    # DELETE can remove rows from a table.
    "DELETE",

    # DROP can delete a table or database object.
    "DROP",

    # UPDATE can modify existing data.
    "UPDATE",

    # ALTER can change table structure.
    "ALTER",

    # TRUNCATE can remove all rows from a table.
    "TRUNCATE",

    # INSERT can add new rows.
    "INSERT",

    # CREATE can create database objects.
    "CREATE",

    # GRANT can give permissions.
    "GRANT",

    # REVOKE can remove permissions.
    "REVOKE"
]

# Define a function to validate whether SQL is safe.
def validate_sql(sql):
    # Remove leading/trailing spaces and convert SQL to uppercase for checking.
    upper_sql = sql.strip().upper()

    # Parse the SQL using sqlparse.
    parsed = sqlparse.parse(sql)

    # If no SQL statement is found, mark it unsafe.
    if not parsed:
        # Return false with a reason.
        return False, "No valid SQL statement found."

    # If more than one statement is found, block it.
    if len(parsed) > 1:
        # Return false because multiple statements can be risky.
        return False, "Multiple SQL statements are not allowed."

    # Check if SQL starts with SELECT.
    if not upper_sql.startswith("SELECT"):
        # Return false because only SELECT queries are allowed.
        return False, "Only SELECT queries are allowed."

    # Loop through every dangerous keyword.
    for keyword in DANGEROUS_KEYWORDS:
        # Check whether the dangerous keyword appears in SQL.
        if keyword in upper_sql:
            # Return false because unsafe keyword was found.
            return False, f"Blocked unsafe SQL keyword: {keyword}"

    # If all checks pass, return true.
    return True, "SQL query is safe."