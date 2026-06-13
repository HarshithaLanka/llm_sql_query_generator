// Import useState from React to store changing values in the component.
import { useState } from "react";

// Import useEffect from React to run code when the component first loads.
import { useEffect } from "react";

// Import axios so we can send API requests to the FastAPI backend.
import axios from "axios";

// Import the CSS file for styling.
import "./App.css";

// Create backend base URL in one place.
const API_BASE_URL = "http://127.0.0.1:8000";

// Create the main App component.
function App() {
  // Store the user's natural language question.
  const [question, setQuestion] = useState("");

  // Store the backend response.
  const [response, setResponse] = useState(null);

  // Track loading state for asking a question.
  const [loading, setLoading] = useState(false);

  // Store page-level error messages.
  const [error, setError] = useState("");

  // Store database connection form values.
  const [dbConfig, setDbConfig] = useState({
    db_type: "postgresql",
    host: "localhost",
    port: "5432",
    database: "safesql_copilot",
    username: "safesql_readonly",
    password: "readonly_password",
    sslmode: "disable",
  });

  // Store database connection status.
  const [isDbConnected, setIsDbConnected] = useState(false);

  // Store session ID returned from backend.
  const [sessionId, setSessionId] = useState("");

  // Track loading state for database connection.
  const [connecting, setConnecting] = useState(false);

  // Store database connection message.
  const [dbMessage, setDbMessage] = useState("");

  // Restore session ID when page reloads.
  useEffect(() => {
    // Read old session ID from localStorage.
    const savedSessionId = localStorage.getItem("db_session_id");

    // If old session ID exists, mark UI as connected.
    if (savedSessionId) {
      setSessionId(savedSessionId);
      setIsDbConnected(true);
      setDbMessage("Previous database session restored.");
    }
  }, []);

  // Update database form values.
  const handleDbInputChange = (event) => {
    // Store changed field name.
    const fieldName = event.target.name;

    // Store changed field value.
    const fieldValue = event.target.value;

    // Update only changed field.
    setDbConfig({
      ...dbConfig,
      [fieldName]: fieldValue,
    });
  };

  // Connect user database.
  const handleConnectDatabase = async () => {
    // Clear old DB message.
    setDbMessage("");

    // Clear old error.
    setError("");

    // Clear old response.
    setResponse(null);

    // Validate host.
    if (!dbConfig.host.trim()) {
      setDbMessage("Please enter database host.");
      return;
    }

    // Validate database name.
    if (!dbConfig.database.trim()) {
      setDbMessage("Please enter database name.");
      return;
    }

    // Validate username.
    if (!dbConfig.username.trim()) {
      setDbMessage("Please enter username.");
      return;
    }

    // Start connecting state.
    setConnecting(true);

    // Call backend safely.
    try {
      // Send database connection details to backend.
      const apiResponse = await axios.post(`${API_BASE_URL}/api/connect-db`, {
        db_type: dbConfig.db_type,
        host: dbConfig.host,
        port: Number(dbConfig.port),
        database: dbConfig.database,
        username: dbConfig.username,
        password: dbConfig.password,
        sslmode: dbConfig.sslmode,
      });

      // Store new session ID.
      const newSessionId = apiResponse.data.session_id;

      // Save session ID in state.
      setSessionId(newSessionId);

      // Save session ID in browser storage.
      localStorage.setItem("db_session_id", newSessionId);

      // Mark DB as connected.
      setIsDbConnected(true);

      // Show success message.
      setDbMessage("Database connected successfully. You can now ask questions.");
    } catch (err) {
      // Print error in console.
      console.error(err);

      // Read backend error if available.
      const backendMessage = err.response?.data?.detail;

      // Show readable message.
      setDbMessage(backendMessage || "Database connection failed. Please check your details.");

      // Mark DB as disconnected.
      setIsDbConnected(false);

      // Clear session ID.
      setSessionId("");

      // Remove old session ID.
      localStorage.removeItem("db_session_id");
    } finally {
      // Stop connecting state.
      setConnecting(false);
    }
  };

  // Disconnect current database.
  const handleDisconnectDatabase = () => {
    // Remove saved session ID.
    localStorage.removeItem("db_session_id");

    // Clear session state.
    setSessionId("");

    // Mark DB as disconnected.
    setIsDbConnected(false);

    // Clear old messages.
    setDbMessage("");

    // Clear old response.
    setResponse(null);

    // Clear old error.
    setError("");
  };

  // Ask natural language question.
  const handleAskQuestion = async () => {
    // Clear old error.
    setError("");

    // Clear old response.
    setResponse(null);

    // Require database connection first.
    if (!sessionId) {
      setError("Please connect your database first.");
      return;
    }

    // Require question.
    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    // Start loading.
    setLoading(true);

    // Call backend safely.
    try {
      // Send question and session ID to backend.
      const apiResponse = await axios.post(`${API_BASE_URL}/ask`, {
        session_id: sessionId,
        question: question,
      });

      // Store backend response.
      setResponse(apiResponse.data);
    } catch (err) {
      // Print error in browser console.
      console.error(err);

      // Read backend error if available.
      const backendMessage = err.response?.data?.detail;

      // Show readable message.
      setError(backendMessage || "Something went wrong while calling the backend.");
    } finally {
      // Stop loading.
      setLoading(false);
    }
  };

  // Fill question with example.
  const useExampleQuestion = (exampleText) => {
    // Set selected example as question.
    setQuestion(exampleText);
  };

  // Render result table dynamically.
  const renderResultsTable = () => {
    // Do not render when there is no response.
    if (!response) {
      return null;
    }

    // Show empty message if no results exist.
    if (!response.results || response.results.length === 0) {
      return <p className="empty-text">No results found.</p>;
    }

    // Get columns from first result object.
    const columns = Object.keys(response.results[0]);

    // Return table UI.
    return (
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>

          <tbody>
            {response.results.map((row, rowIndex) => (
              <tr key={rowIndex}>
                {columns.map((column) => (
                  <td key={column}>{String(row[column])}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  // Return page UI.
  return (
    <div className="page">
      <div className="background-glow glow-one"></div>
      <div className="background-glow glow-two"></div>

      <div className="shell">
        <header className="hero">
          <div className="brand-pill">
            <span className="brand-dot"></span>
            LLM-powered PostgreSQL assistant
          </div>

          <h1>SafeSQL Copilot</h1>

          <p className="subtitle">
            Connect your database, ask questions in plain English, and run only safe read-only SQL queries.
          </p>

          <div className="hero-stats">
            <div className="stat-card">
              <span>01</span>
              Connect DB
            </div>

            <div className="stat-card">
              <span>02</span>
              Generate SQL
            </div>

            <div className="stat-card">
              <span>03</span>
              Validate Safety
            </div>

            <div className="stat-card">
              <span>04</span>
              View Results
            </div>
          </div>
        </header>

        <main className="main-grid">
          <section className="panel connect-panel">
            <div className="section-top">
              <div>
                <p className="eyebrow">Step 1</p>
                <h2>Connect Database</h2>
              </div>

              <span className={isDbConnected ? "db-status connected" : "db-status disconnected"}>
                <span className="status-dot"></span>
                {isDbConnected ? "Connected" : "Not Connected"}
              </span>
            </div>

            {!isDbConnected && (
              <>
                <p className="section-help">
                  Enter PostgreSQL connection details. Use <b>disable</b> for local DB and <b>require</b> for cloud DB.
                </p>

                <div className="db-grid">
                  <div className="field">
                    <label>Host</label>
                    <input
                      name="host"
                      type="text"
                      value={dbConfig.host}
                      onChange={handleDbInputChange}
                      placeholder="localhost or cloud host"
                    />
                  </div>

                  <div className="field">
                    <label>Port</label>
                    <input
                      name="port"
                      type="number"
                      value={dbConfig.port}
                      onChange={handleDbInputChange}
                      placeholder="5432"
                    />
                  </div>

                  <div className="field">
                    <label>Database Name</label>
                    <input
                      name="database"
                      type="text"
                      value={dbConfig.database}
                      onChange={handleDbInputChange}
                      placeholder="safesql_copilot"
                    />
                  </div>

                  <div className="field">
                    <label>Username</label>
                    <input
                      name="username"
                      type="text"
                      value={dbConfig.username}
                      onChange={handleDbInputChange}
                      placeholder="readonly user"
                    />
                  </div>

                  <div className="field">
                    <label>Password</label>
                    <input
                      name="password"
                      type="password"
                      value={dbConfig.password}
                      onChange={handleDbInputChange}
                      placeholder="database password"
                    />
                  </div>

                  <div className="field">
                    <label>SSL Mode</label>
                    <select name="sslmode" value={dbConfig.sslmode} onChange={handleDbInputChange}>
                      <option value="disable">disable - Local DB</option>
                      <option value="require">require - Cloud DB</option>
                    </select>
                  </div>
                </div>

                <button className="primary-button full-button" onClick={handleConnectDatabase} disabled={connecting}>
                  {connecting ? "Connecting..." : "Connect Database"}
                </button>
              </>
            )}

            {isDbConnected && (
              <div className="connected-box">
                <div>
                  <h3>Database session active</h3>
                  <p>Your questions will run against the connected database.</p>
                </div>

                <button className="secondary-button" onClick={handleDisconnectDatabase}>
                  Disconnect
                </button>
              </div>
            )}

            {dbMessage && <p className={isDbConnected ? "message success-message" : "message"}>{dbMessage}</p>}
          </section>

          <section className="panel ask-panel">
            <div className="section-top">
              <div>
                <p className="eyebrow">Step 2</p>
                <h2>Ask Database</h2>
              </div>
            </div>

            <p className="section-help">
              Ask a clear question. The assistant will generate SQL, validate it, explain it, and return results.
            </p>

            <div className="examples">
              <button type="button" onClick={() => useExampleQuestion("Give me all students from the database")}>
                All students
              </button>

              <button type="button" onClick={() => useExampleQuestion("Show the first 5 students")}>
                First 5 rows
              </button>

              <button type="button" onClick={() => useExampleQuestion("Count how many students are there")}>
                Count records
              </button>
            </div>

            <label>Enter your question</label>

            <textarea
              placeholder="Example: Give me all students from the database"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              disabled={!isDbConnected}
            />

            <button className="primary-button ask-button" onClick={handleAskQuestion} disabled={loading || !isDbConnected}>
              {loading ? "Generating SQL..." : "Ask Database"}
            </button>

            {!isDbConnected && (
              <p className="hint-text">Connect your database first to enable the question box.</p>
            )}
          </section>
        </main>

        {error && <div className="error-banner">{error}</div>}

        {response && (
          <section className="results-panel">
            <div className="results-header">
              <div>
                <p className="eyebrow">Step 3</p>
                <h2>Query Output</h2>
              </div>

              <div className="status-row">
                <span className={response.safe ? "safe" : "blocked"}>
                  {response.safe ? "Safe Query" : "Blocked Query"}
                </span>

                <span className="latency">{response.execution_time_ms} ms</span>

                <span className="correction">
                  {response.self_corrected ? "Self-corrected" : "Original SQL"}
                </span>
              </div>
            </div>

            <div className="result-grid">
              <div className="result-card sql-card">
                <h3>Generated SQL</h3>
                <pre>{response.generated_sql}</pre>
              </div>

              {response.repaired_sql && (
                <div className="result-card sql-card">
                  <h3>Repaired SQL</h3>
                  <pre>{response.repaired_sql}</pre>
                </div>
              )}

              <div className="result-card">
                <h3>Explanation</h3>
                <p>{response.explanation}</p>
              </div>

              <div className="result-card">
                <h3>Safety Message</h3>
                <p>{response.message}</p>
              </div>
            </div>

            <div className="table-card">
              <h3>Results</h3>
              {renderResultsTable()}
            </div>
          </section>
        )}
      </div>
    </div>
  );
}

// Export App component so React can render it.
export default App;