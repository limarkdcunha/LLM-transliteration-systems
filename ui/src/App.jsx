import axios from "axios";
import { useState } from "react";

function App() {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);

    const text = input.trim();
    if (!text) {
      setError("Please enter some romanized Marathi text.");
      return;
    }

    setLoading(true);
    try {
      const res = await axios.post("http://127.0.0.1:5001/api/transliterate", {
        text,
      });
      setResult(res.data);
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.error || "Something went wrong. Check backend logs."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <h2>Marathi Transliteration Demo</h2>
        <p style={{ marginBottom: "1rem" }}>
          Type romanized Marathi; compare Rule-based, Pure LLM, and Hybrid
          outputs.
        </p>

        <form onSubmit={handleSubmit} style={styles.form}>
          <textarea
            style={styles.textarea}
            rows={3}
            // placeholder="e.g. mala book paije, kuthe chala ahes tu"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button type="submit" style={styles.button} disabled={loading}>
            {loading ? "Transliterating..." : "Transliterate"}
          </button>
        </form>

        {error && <div style={styles.error}>{error}</div>}

        {result && (
          <div style={styles.results}>
            <div style={styles.row}>
              <span style={styles.label}>Input</span>
              <span style={styles.value}>{result.input}</span>
            </div>
            <div style={styles.row}>
              <span style={styles.label}>Rule-based</span>
              <span style={styles.value}>{result.rule_based}</span>
            </div>
            <div style={styles.row}>
              <span style={styles.label}>Pure LLM</span>
              <span style={styles.value}>{result.llm_based}</span>
            </div>
            <div style={styles.row}>
              <span style={styles.label}>Hybrid</span>
              <span style={{ ...styles.value, fontWeight: 600 }}>
                {result.hybrid}
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    display: "flex",
    justifyContent: "center",
    alignItems: "flex-start",
    background: "#f4f4f5",
    padding: "2rem",
    fontFamily: "system-ui, sans-serif",
  },
  card: {
    width: "100%",
    maxWidth: "700px",
    background: "#ffffff",
    padding: "1.75rem",
    borderRadius: "0.75rem",
    boxShadow: "0 8px 20px rgba(15, 23, 42, 0.12)",
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: "0.75rem",
    marginBottom: "1rem",
  },
  textarea: {
    width: "100%",
    padding: "0.75rem",
    borderRadius: "0.5rem",
    border: "1px solid #e5e7eb",
    fontSize: "0.95rem",
    resize: "vertical",
  },
  button: {
    alignSelf: "flex-start",
    padding: "0.5rem 1.25rem",
    borderRadius: "999px",
    border: "none",
    background: "#2563eb",
    color: "white",
    fontSize: "0.9rem",
    cursor: "pointer",
  },
  error: {
    marginTop: "0.5rem",
    padding: "0.5rem 0.75rem",
    background: "#fee2e2",
    color: "#b91c1c",
    borderRadius: "0.5rem",
    fontSize: "0.85rem",
  },
  results: {
    marginTop: "1.25rem",
    borderTop: "1px solid #e5e7eb",
    paddingTop: "1rem",
    display: "flex",
    flexDirection: "column",
    gap: "0.5rem",
  },
  row: {
    display: "flex",
    gap: "0.75rem",
  },
  label: {
    width: "100px",
    fontWeight: 600,
    fontSize: "0.9rem",
    color: "#4b5563",
  },
  value: {
    fontSize: "1rem",
  },
};

export default App;
