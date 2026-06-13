# Import Optional to make session_id optional.
from typing import Optional

# Import BaseModel to create request body models.
from pydantic import BaseModel


# Create a model for user database connection details.
class DatabaseConnectionRequest(BaseModel):
    # Store database type, for now you can support only PostgreSQL.
    db_type: str = "postgresql"

    # Store database host.
    host: str

    # Store database port.
    port: int = 5432

    # Store database name.
    database: str

    # Store database username.
    username: str

    # Store database password.
    password: str

    # Store SSL mode, useful for cloud databases.
    sslmode: str = "require"


# Create a model for asking database questions.
class QuestionRequest(BaseModel):
    # Store session ID returned after database connection.
    # Optional means old local/default database flow can still work.
    session_id: Optional[str] = None

    # Store user's natural language question.
    question: str