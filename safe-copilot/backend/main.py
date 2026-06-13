# Import time so we can measure how long query execution takes.
import time

# Import FastAPI to create the backend application.
from fastapi import FastAPI

# Import HTTPException to return proper API error messages.
from fastapi import HTTPException

# Import CORSMiddleware so frontend can call backend later.
from fastapi.middleware.cors import CORSMiddleware

# Import request model used when user asks a database question.
from models import QuestionRequest

# Import request model used when user connects their own database.
from models import DatabaseConnectionRequest

# Import schema extraction function from schema_extractor.py.
from schema_extractor import extract_schema

# Import prompt builder function from prompt_builder.py.
from prompt_builder import build_sql_prompt

# Import LLM SQL generation function from llm_client.py.
from llm_client import generate_sql_from_llm

# Import SQL cleaner function from sql_cleaner.py.
from sql_cleaner import clean_sql

# Import SQL validator function from sql_validator.py.
from sql_validator import validate_sql

# Import query execution function from query_executor.py.
from query_executor import execute_query

# Import SQL explanation function from sql_explainer.py.
from sql_explainer import explain_sql

# Import SQL repair function from sql_repairer.py.
from sql_repairer import repair_sql_with_error

# Import function that tests and stores the user's database connection.
from db_connection_manager import connect_user_database

# Import function that gets a stored user database connection using session_id.
from db_connection_manager import get_user_database_config


# Create a FastAPI app object.
app = FastAPI(
    # Set the API title shown in Swagger docs.
    title="SafeSQL Copilot API",

    # Set a short description for the API.
    description="A guardrailed Text-to-SQL assistant for PostgreSQL.",

    # Set the API version.
    version="1.0.0"
)


# Add CORS middleware so React frontend can access this backend.
app.add_middleware(
    # Use FastAPI's CORS middleware class.
    CORSMiddleware,

    # Allow frontend running on localhost ports.
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:8000"
    ],

    # Allow cookies or authentication headers if needed later.
    allow_credentials=True,

    # Allow all HTTP methods like GET and POST.
    allow_methods=["*"],

    # Allow all headers.
    allow_headers=["*"],
)


# This helper extracts schema from either user's connected DB or your default DB.
def extract_schema_for_database(db_config=None):
    # If user database config exists, extract schema from user's database.
    if db_config:
        # This requires schema_extractor.py to support extract_schema(db_config).
        return extract_schema(db_config)

    # If no user database config exists, extract schema from your default local database.
    return extract_schema()


# This helper executes SQL on either user's connected DB or your default DB.
def execute_query_for_database(sql, db_config=None):
    # If user database config exists, execute query on user's database.
    if db_config:
        # This requires query_executor.py to support execute_query(sql, db_config).
        return execute_query(sql, db_config)

    # If no user database config exists, execute query on your default local database.
    return execute_query(sql)


# Create a health-check route to verify backend is running.
@app.get("/")
def home():
    # Return a simple message.
    return {"message": "SafeSQL Copilot backend is running."}


# Create an API route to display the extracted default PostgreSQL schema.
@app.get("/schema")
def get_schema():
    # Extract the current default database schema.
    schema_text = extract_schema_for_database()

    # Return the schema text in JSON format.
    return {
        # The schema key contains table, column, and relationship information.
        "schema": schema_text
    }


# Create API endpoint for connecting user's own database.
@app.post("/api/connect-db")
def connect_db(request: DatabaseConnectionRequest):
    # Start a try block to catch database connection errors.
    try:
        # Test user's database connection and create a session ID.
        session_id = connect_user_database(request)

        # Extract schema from the user's connected database.
        schema = extract_schema_for_database(request)

        # Return success response to frontend.
        return {
            "success": True,
            "session_id": session_id,
            "schema": schema,
            "message": "Database connected successfully"
        }

    # Catch any database connection error.
    except Exception as e:
        # Return readable error message to frontend.
        raise HTTPException(status_code=400, detail=str(e))


# Create an API route to ask a natural language database question.
@app.post("/ask")
def ask_question(request: QuestionRequest):
    # Start a try block to catch all unexpected backend errors.
    try:
        # Get session_id from request if frontend sends it.
        session_id = getattr(request, "session_id", None)

        # Create empty database config by default.
        db_config = None

        # If session_id exists, get that user's database configuration.
        if session_id:
            # Retrieve user's database details using session_id.
            db_config = get_user_database_config(session_id)

            # If session_id is invalid or expired, return error.
            if not db_config:
                # Stop request because backend does not know which database to use.
                raise HTTPException(
                    status_code=400,
                    detail="Database session not found. Please connect your database again."
                )

        # Extract schema from user's database if session exists, otherwise from default database.
        schema_text = extract_schema_for_database(db_config)

        # Build a schema-aware prompt using the user question and selected database schema.
        prompt = build_sql_prompt(request.question, schema_text)

        # Send the prompt to Ollama and get raw LLM output.
        raw_llm_output = generate_sql_from_llm(prompt)

        # Clean the raw LLM output to extract only SQL.
        sql = clean_sql(raw_llm_output)

        # Validate whether the generated SQL is safe.
        is_safe, safety_message = validate_sql(sql)

        # If the SQL is unsafe, block it before execution.
        if not is_safe:
            # Return blocked response without executing SQL.
            return {
                "question": request.question,
                "generated_sql": sql,
                "safe": False,
                "message": safety_message,
                "execution_time_ms": 0,
                "self_corrected": False,
                "explanation": "This query was blocked because it failed the safety validation checks.",
                "results": []
            }

        # Store the query execution start time.
        start_time = time.time()

        # Start a nested try block for SQL execution.
        try:
            # Try to execute the original safe SQL query on selected database.
            results = execute_query_for_database(sql, db_config)

            # Store the query execution end time.
            end_time = time.time()

            # Calculate execution time in milliseconds.
            execution_time_ms = round((end_time - start_time) * 1000, 2)

            # Generate a simple English explanation for the successful SQL query.
            explanation = explain_sql(sql)

            # Return successful response for original SQL.
            return {
                "question": request.question,
                "generated_sql": sql,
                "safe": True,
                "message": safety_message,
                "execution_time_ms": execution_time_ms,
                "self_corrected": False,
                "explanation": explanation,
                "results": results
            }

        # Catch database execution errors, such as wrong joins or missing tables.
        except Exception as db_error:
            # Convert database error into string form.
            db_error_message = str(db_error)

            # Ask the LLM to repair the failed SQL using schema and error message.
            repaired_raw_sql = repair_sql_with_error(
                user_question=request.question,
                failed_sql=sql,
                error_message=db_error_message,
                schema_text=schema_text
            )

            # Clean the repaired SQL returned by the LLM.
            repaired_sql = clean_sql(repaired_raw_sql)

            # Validate whether the repaired SQL is safe.
            repaired_is_safe, repaired_safety_message = validate_sql(repaired_sql)

            # If repaired SQL is unsafe, block it.
            if not repaired_is_safe:
                # Return failed repair response.
                return {
                    "question": request.question,
                    "generated_sql": sql,
                    "repaired_sql": repaired_sql,
                    "safe": False,
                    "message": repaired_safety_message,
                    "execution_time_ms": 0,
                    "self_corrected": True,
                    "explanation": "The original SQL failed, and the repaired SQL was blocked by safety validation.",
                    "database_error": db_error_message,
                    "results": []
                }

            # Store repaired query execution start time.
            repair_start_time = time.time()

            # Execute the repaired safe SQL query on selected database.
            repaired_results = execute_query_for_database(repaired_sql, db_config)

            # Store repaired query execution end time.
            repair_end_time = time.time()

            # Calculate repaired query execution time in milliseconds.
            repaired_execution_time_ms = round((repair_end_time - repair_start_time) * 1000, 2)

            # Generate explanation for the repaired SQL.
            repaired_explanation = explain_sql(repaired_sql)

            # Return successful response after self-correction.
            return {
                "question": request.question,
                "generated_sql": sql,
                "repaired_sql": repaired_sql,
                "safe": True,
                "message": "Original SQL failed, but self-correction repaired and executed the query successfully.",
                "execution_time_ms": repaired_execution_time_ms,
                "self_corrected": True,
                "database_error": db_error_message,
                "explanation": repaired_explanation,
                "results": repaired_results
            }

    # Catch FastAPI HTTP errors separately.
    except HTTPException as http_error:
        # Re-raise HTTPException without changing it.
        raise http_error

    # Catch any unexpected error outside SQL execution.
    except Exception as error:
        # Raise a clean FastAPI error response.
        raise HTTPException(status_code=500, detail=str(error))


# Optional alias route if your frontend uses /api/ask instead of /ask.
@app.post("/api/ask")
def ask_question_api(request: QuestionRequest):
    # Reuse the same ask_question function.
    return ask_question(request)