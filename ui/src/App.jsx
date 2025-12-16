import axios from "axios";
import { useEffect, useState } from "react";

function App() {
  const [mode, setMode] = useState("interactive");

  const [inputText, setInputText] = useState("");
  const [words, setWords] = useState([]);
  const [currentWordIndex, setCurrentWordIndex] = useState(null);
  const [alternatives, setAlternatives] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [sessionStats, setSessionStats] = useState(null);

  const [batchInput, setBatchInput] = useState("");
  const [batchResult, setBatchResult] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setSessionId(
      `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
    );
  }, []);

  const handleInputChange = (e) => {
    const text = e.target.value;
    setInputText(text);

    const wordArray = text.split(/\s+/).filter((w) => w.length > 0);

    setWords((prevWords) => {
      const updated = wordArray.map((romanized, idx) => {
        const existing = prevWords.find((w) => w.index === idx);
        if (existing && existing.romanized === romanized) {
          return existing;
        }
        return {
          index: idx,
          romanized,
          ruleBased: null,
          llmCorrected: null,
          userSelected: null,
          confidence: null,
          needsAttention: false,
          isProcessing: false,
        };
      });
      return updated;
    });
  };

  const processWord = async (wordIndex) => {
    const word = words[wordIndex];
    if (!word || word.isProcessing) return;

    setWords((prev) =>
      prev.map((w, idx) =>
        idx === wordIndex ? { ...w, isProcessing: true } : w
      )
    );

    try {
      const previousContext = words
        .slice(0, wordIndex)
        .filter((w) => w.userSelected)
        .map((w) => ({ devanagari: w.userSelected }));

      const res = await axios.post(
        "http://127.0.0.1:5001/api/transliterate-word",
        {
          word: word.romanized,
          previousContext,
          sessionId,
        }
      );

      setWords((prev) =>
        prev.map((w, idx) =>
          idx === wordIndex
            ? {
                ...w,
                ruleBased: res.data.rule_based,
                llmCorrected: res.data.llm_corrected,
                confidence: res.data.agreement_confidence,
                needsAttention: res.data.needs_attention,
                errorType: res.data.error_type,
                isProcessing: false,
              }
            : w
        )
      );
    } catch (err) {
      console.error(err);
      setWords((prev) =>
        prev.map((w, idx) =>
          idx === wordIndex ? { ...w, isProcessing: false } : w
        )
      );
      setError(`Failed to process word: ${word.romanized}`);
    }
  };

  const showAlternatives = async (wordIndex) => {
    setCurrentWordIndex(wordIndex);
    setLoading(true);
    setError("");

    try {
      const word = words[wordIndex];
      const previousContext = words
        .slice(0, wordIndex)
        .filter((w) => w.userSelected)
        .map((w) => ({ devanagari: w.userSelected }));

      const res = await axios.post(
        "http://127.0.0.1:5001/api/word-alternatives",
        {
          word: word.romanized,
          previousContext,
          numAlternatives: 4,
          sessionId,
        }
      );

      setAlternatives(res.data.alternatives || []);
    } catch (err) {
      console.error(err);
      setError("Failed to fetch alternatives");
    } finally {
      setLoading(false);
    }
  };

  const selectWord = async (wordIndex, selectedText, source) => {
    console.log(source);

    const word = words[wordIndex];

    setWords((prev) =>
      prev.map((w, idx) =>
        idx === wordIndex ? { ...w, userSelected: selectedText } : w
      )
    );

    // Record choice for evaluation
    try {
      await axios.post("http://127.0.0.1:5001/api/record-choice", {
        sessionId,
        romanized: word.romanized,
        ruleBased: word.ruleBased,
        llmSuggested: word.llmCorrected,
        userSelected: selectedText,
        timestamp: Date.now(),
      });

      // Refresh session stats
      fetchSessionStats();
    } catch (err) {
      console.error("Failed to record choice:", err);
    }

    // Close alternatives modal
    setCurrentWordIndex(null);
    setAlternatives([]);

    // Auto-process next word if it exists and hasn't been processed
    const nextIndex = wordIndex + 1;
    if (nextIndex < words.length && !words[nextIndex].ruleBased) {
      setTimeout(() => processWord(nextIndex), 300);
    }
  };

  const fetchSessionStats = async () => {
    if (!sessionId) return;

    try {
      const res = await axios.get(
        `http://127.0.0.1:5001/api/session-stats/${sessionId}`
      );
      setSessionStats(res.data);
    } catch (err) {
      console.error("Failed to fetch stats:", err);
    }
  };

  const processAllWords = () => {
    words.forEach((_, idx) => {
      if (!words[idx].ruleBased) {
        setTimeout(() => processWord(idx), idx * 200);
      }
    });
  };

  const resetInteractive = () => {
    setInputText("");
    setWords([]);
    setCurrentWordIndex(null);
    setAlternatives([]);
    setError("");
  };

  const handleBatchSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setBatchResult(null);

    const text = batchInput.trim();
    if (!text) {
      setError("Please enter some romanized Marathi text.");
      return;
    }

    setLoading(true);
    try {
      const res = await axios.post("http://127.0.0.1:5001/api/transliterate", {
        text,
      });
      setBatchResult(res.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        maxWidth: "1200px",
        margin: "0 auto",
        padding: "20px",
        fontFamily: "system-ui, -apple-system, sans-serif",
      }}
    >
      <h1 style={{ textAlign: "center", color: "#333" }}>
        Interactive Marathi Transliteration
      </h1>
      <p style={{ textAlign: "center", color: "#666", marginBottom: "30px" }}>
        Type romanized Marathi and correct word-by-word with AI assistance
      </p>

      {/* Mode Toggle */}
      <div
        style={{
          display: "flex",
          justifyContent: "center",
          gap: "10px",
          marginBottom: "30px",
        }}
      >
        <button
          onClick={() => setMode("interactive")}
          style={{
            padding: "10px 24px",
            borderRadius: "8px",
            border:
              mode === "interactive" ? "2px solid #007bff" : "1px solid #ddd",
            background: mode === "interactive" ? "#007bff" : "white",
            color: mode === "interactive" ? "white" : "#333",
            fontWeight: "600",
            cursor: "pointer",
          }}
        >
          Interactive Mode
        </button>
        {/* <button
          onClick={() => setMode("batch")}
          style={{
            padding: "10px 24px",
            borderRadius: "8px",
            border: mode === "batch" ? "2px solid #007bff" : "1px solid #ddd",
            background: mode === "batch" ? "#007bff" : "white",
            color: mode === "batch" ? "white" : "#333",
            fontWeight: "600",
            cursor: "pointer",
          }}
        >
          Batch Compare Mode
        </button> */}
      </div>

      {/* Error Display */}
      {error && (
        <div
          style={{
            padding: "12px",
            background: "#fee",
            border: "1px solid #fcc",
            borderRadius: "6px",
            color: "#c33",
            marginBottom: "20px",
          }}
        >
          {error}
        </div>
      )}

      {/* INTERACTIVE MODE UI */}
      {mode === "interactive" && (
        <div>
          {/* Input Area */}
          <div style={{ marginBottom: "20px" }}>
            <textarea
              value={inputText}
              onChange={handleInputChange}
              placeholder="Type romanized Marathi here... (e.g., namaste kasa aahes)"
              style={{
                width: "100%",
                minHeight: "80px",
                padding: "12px",
                fontSize: "16px",
                borderRadius: "8px",
                border: "2px solid #ddd",
                fontFamily: "monospace",
                resize: "vertical",
              }}
            />
            <div
              style={{
                display: "flex",
                gap: "10px",
                marginTop: "10px",
              }}
            >
              <button
                onClick={processAllWords}
                disabled={words.length === 0}
                style={{
                  padding: "10px 20px",
                  background: "#28a745",
                  color: "white",
                  border: "none",
                  borderRadius: "6px",
                  cursor: words.length === 0 ? "not-allowed" : "pointer",
                  fontWeight: "600",
                  opacity: words.length === 0 ? 0.5 : 1,
                }}
              >
                Process All Words
              </button>
              <button
                onClick={resetInteractive}
                style={{
                  padding: "10px 20px",
                  background: "#6c757d",
                  color: "white",
                  border: "none",
                  borderRadius: "6px",
                  cursor: "pointer",
                  fontWeight: "600",
                }}
              >
                Reset
              </button>
              <button
                onClick={fetchSessionStats}
                disabled={!sessionId}
                style={{
                  padding: "10px 20px",
                  background: "#17a2b8",
                  color: "white",
                  border: "none",
                  borderRadius: "6px",
                  cursor: sessionId ? "pointer" : "not-allowed",
                  fontWeight: "600",
                  opacity: sessionId ? 1 : 0.5,
                }}
              >
                Show Stats
              </button>
            </div>
          </div>

          {/* Session Stats */}
          {sessionStats && (
            <div
              style={{
                padding: "15px",
                background: "#e7f3ff",
                borderRadius: "8px",
                marginBottom: "20px",
                border: "1px solid #b3d9ff",
              }}
            >
              <h3 style={{ margin: "0 0 10px 0", fontSize: "16px" }}>
                Session Statistics
              </h3>
              <div style={{ display: "flex", gap: "20px", fontSize: "14px" }}>
                <span>
                  ✅ LLM Accepted:{" "}
                  <strong>{sessionStats.accepted_llm || 0}</strong>
                </span>
                <span>
                  📋 Rule-based Accepted:{" "}
                  <strong>{sessionStats.accepted_rule || 0}</strong>
                </span>
                <span>
                  ✏️ Manual Edits:{" "}
                  <strong>{sessionStats.manual_edits || 0}</strong>
                </span>
              </div>
            </div>
          )}

          {/* Words Display */}
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: "12px",
              marginBottom: "30px",
            }}
          >
            {words.map((word, idx) => (
              <WordCard
                key={idx}
                word={word}
                onProcess={() => processWord(idx)}
                onShowAlternatives={() => showAlternatives(idx)}
                onQuickSelect={(text, source) => selectWord(idx, text, source)}
              />
            ))}
          </div>

          {/* Final Output */}
          {words.length > 0 && (
            <div
              style={{
                padding: "20px",
                background: "#f8f9fa",
                borderRadius: "8px",
                border: "2px solid #dee2e6",
              }}
            >
              <h3 style={{ margin: "0 0 12px 0", fontSize: "18px" }}>
                Final Output
              </h3>
              <div
                style={{
                  fontSize: "24px",
                  fontWeight: "600",
                  color: "#333",
                  lineHeight: "1.6",
                  fontFamily: "'Noto Sans Devanagari', sans-serif",
                }}
              >
                {words.map((w) => w.userSelected || w.romanized).join(" ")}
              </div>
              <div
                style={{
                  marginTop: "12px",
                  fontSize: "14px",
                  color: "#666",
                }}
              >
                Progress: {words.filter((w) => w.userSelected).length} /{" "}
                {words.length} words corrected
              </div>
            </div>
          )}

          {/* Alternatives Modal */}
          {currentWordIndex !== null && (
            <AlternativesModal
              word={words[currentWordIndex]}
              alternatives={alternatives}
              onSelect={(text, source) =>
                selectWord(currentWordIndex, text, source)
              }
              onClose={() => {
                setCurrentWordIndex(null);
                setAlternatives([]);
              }}
              loading={loading}
            />
          )}
        </div>
      )}

      {/* BATCH MODE UI (Original) */}
      {mode === "batch" && (
        <div>
          <form onSubmit={handleBatchSubmit} style={{ marginBottom: "30px" }}>
            <textarea
              value={batchInput}
              onChange={(e) => setBatchInput(e.target.value)}
              placeholder="Enter full sentence in romanized Marathi..."
              style={{
                width: "100%",
                minHeight: "100px",
                padding: "12px",
                fontSize: "16px",
                borderRadius: "8px",
                border: "2px solid #ddd",
                marginBottom: "12px",
                fontFamily: "monospace",
              }}
            />
            <button
              type="submit"
              disabled={loading}
              style={{
                width: "100%",
                padding: "12px",
                background: "#007bff",
                color: "white",
                border: "none",
                borderRadius: "8px",
                fontSize: "16px",
                fontWeight: "600",
                cursor: loading ? "not-allowed" : "pointer",
                opacity: loading ? 0.6 : 1,
              }}
            >
              {loading ? "Processing..." : "Compare Systems"}
            </button>
          </form>

          {batchResult && (
            <div
              style={{ display: "flex", flexDirection: "column", gap: "15px" }}
            >
              <ResultCard
                title="Input"
                content={batchResult.input}
                color="#6c757d"
              />
              <ResultCard
                title="Rule-Based"
                content={batchResult.rule_based}
                color="#dc3545"
              />
              <ResultCard
                title="LLM-Based"
                content={batchResult.llm_based}
                color="#28a745"
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ============ COMPONENT: WordCard ============
function WordCard({ word, onProcess, onShowAlternatives, onQuickSelect }) {
  const getConfidenceColor = (confidence) => {
    if (confidence === null) return "#ccc";
    if (confidence >= 80) return "#28a745";
    if (confidence >= 50) return "#ffc107";
    return "#dc3545";
  };

  const borderColor = word.userSelected
    ? "#28a745"
    : word.needsAttention
    ? "#ffc107"
    : "#dee2e6";

  return (
    <div
      style={{
        border: `3px solid ${borderColor}`,
        borderRadius: "12px",
        padding: "12px",
        background: "white",
        minWidth: "180px",
        boxShadow: "0 2px 4px rgba(0,0,0,0.1)",
      }}
    >
      {/* Romanized input */}
      <div
        style={{
          fontSize: "14px",
          color: "#666",
          marginBottom: "8px",
          fontFamily: "monospace",
          fontWeight: "600",
        }}
      >
        {word.romanized}
      </div>

      {/* Processing state */}
      {word.isProcessing && (
        <div
          style={{ color: "#007bff", fontSize: "12px", marginBottom: "8px" }}
        >
          Processing...
        </div>
      )}

      {/* Suggestions */}
      {word.ruleBased && !word.isProcessing && (
        <div style={{ marginBottom: "10px" }}>
          <div
            style={{
              fontSize: "18px",
              fontWeight: "600",
              color: "#333",
              marginBottom: "6px",
              fontFamily: "'Noto Sans Devanagari', sans-serif",
            }}
          >
            {word.userSelected || word.llmCorrected}
          </div>

          {!word.userSelected && (
            <div
              style={{ fontSize: "12px", color: "#888", marginBottom: "8px" }}
            >
              Rule: {word.ruleBased}
              {word.confidence !== null && (
                <span
                  style={{
                    marginLeft: "8px",
                    color: getConfidenceColor(word.confidence),
                    fontWeight: "600",
                  }}
                >
                  ({word.confidence}%)
                </span>
              )}
            </div>
          )}
        </div>
      )}

      {/* Action buttons */}
      <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
        {!word.ruleBased && !word.isProcessing && (
          <button
            onClick={onProcess}
            style={{
              padding: "6px 12px",
              background: "#007bff",
              color: "white",
              border: "none",
              borderRadius: "6px",
              fontSize: "12px",
              cursor: "pointer",
              fontWeight: "600",
            }}
          >
            Process
          </button>
        )}

        {word.ruleBased && !word.userSelected && (
          <>
            <button
              onClick={() => onQuickSelect(word.llmCorrected, "llm")}
              style={{
                padding: "6px 12px",
                background: "#28a745",
                color: "white",
                border: "none",
                borderRadius: "6px",
                fontSize: "12px",
                cursor: "pointer",
                fontWeight: "600",
              }}
            >
              ✓ Accept
            </button>
            <button
              onClick={onShowAlternatives}
              style={{
                padding: "6px 12px",
                background: "#ffc107",
                color: "#333",
                border: "none",
                borderRadius: "6px",
                fontSize: "12px",
                cursor: "pointer",
                fontWeight: "600",
              }}
            >
              See Alternatives
            </button>
          </>
        )}

        {word.userSelected && (
          <div
            style={{
              padding: "6px 12px",
              background: "#d4edda",
              borderRadius: "6px",
              fontSize: "12px",
              color: "#155724",
              textAlign: "center",
              fontWeight: "600",
            }}
          >
            ✓ Selected
          </div>
        )}
      </div>
    </div>
  );
}

// ============ COMPONENT: AlternativesModal ============
function AlternativesModal({ word, alternatives, onSelect, onClose, loading }) {
  return (
    <div
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: "rgba(0,0,0,0.5)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 1000,
      }}
    >
      <div
        style={{
          background: "white",
          borderRadius: "12px",
          padding: "24px",
          maxWidth: "500px",
          width: "90%",
          maxHeight: "80vh",
          overflow: "auto",
          boxShadow: "0 10px 40px rgba(0,0,0,0.3)",
        }}
      >
        <h3 style={{ margin: "0 0 16px 0", fontSize: "20px" }}>
          Choose transliteration for:{" "}
          <span style={{ color: "#007bff", fontFamily: "monospace" }}>
            {word.romanized}
          </span>
        </h3>

        {loading ? (
          <div style={{ textAlign: "center", padding: "20px", color: "#666" }}>
            Loading alternatives...
          </div>
        ) : (
          <div
            style={{ display: "flex", flexDirection: "column", gap: "10px" }}
          >
            {alternatives.map((alt, idx) => (
              <button
                key={idx}
                onClick={() => onSelect(alt.devanagari, alt.source)}
                style={{
                  padding: "16px",
                  background: "#f8f9fa",
                  border: "2px solid #dee2e6",
                  borderRadius: "8px",
                  cursor: "pointer",
                  textAlign: "left",
                  transition: "all 0.2s",
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.background = "#e9ecef";
                  e.currentTarget.style.borderColor = "#007bff";
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.background = "#f8f9fa";
                  e.currentTarget.style.borderColor = "#dee2e6";
                }}
              >
                <div
                  style={{
                    fontSize: "24px",
                    fontWeight: "600",
                    marginBottom: "6px",
                    fontFamily: "'Noto Sans Devanagari', sans-serif",
                  }}
                >
                  {alt.devanagari}
                </div>
                <div style={{ fontSize: "12px", color: "#666" }}>
                  <span
                    style={{
                      background: alt.source === "llm" ? "#d4edda" : "#fff3cd",
                      padding: "2px 8px",
                      borderRadius: "4px",
                      marginRight: "8px",
                      fontWeight: "600",
                    }}
                  >
                    {alt.source}
                  </span>
                  {alt.confidence && <span>Confidence: {alt.confidence}%</span>}
                  {alt.reason && (
                    <span style={{ marginLeft: "8px" }}>• {alt.reason}</span>
                  )}
                </div>
              </button>
            ))}

            {/* Manual input option */}
            <div
              style={{
                marginTop: "10px",
                padding: "12px",
                background: "#e7f3ff",
                borderRadius: "8px",
                border: "1px solid #b3d9ff",
              }}
            >
              <label
                style={{
                  fontSize: "14px",
                  color: "#666",
                  display: "block",
                  marginBottom: "6px",
                }}
              >
                Or type your own:
              </label>
              <input
                type="text"
                placeholder="Enter custom transliteration..."
                style={{
                  width: "100%",
                  padding: "8px",
                  borderRadius: "6px",
                  border: "1px solid #ccc",
                  fontSize: "18px",
                  fontFamily: "'Noto Sans Devanagari', sans-serif",
                }}
                onKeyPress={(e) => {
                  if (e.key === "Enter" && e.target.value.trim()) {
                    onSelect(e.target.value.trim(), "manual");
                  }
                }}
              />
            </div>
          </div>
        )}

        <button
          onClick={onClose}
          style={{
            marginTop: "16px",
            padding: "10px 20px",
            background: "#6c757d",
            color: "white",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
            fontWeight: "600",
            width: "100%",
          }}
        >
          Cancel
        </button>
      </div>
    </div>
  );
}

function ResultCard({ title, content, color }) {
  return (
    <div
      style={{
        padding: "16px",
        background: "white",
        border: `3px solid ${color}`,
        borderRadius: "8px",
        boxShadow: "0 2px 4px rgba(0,0,0,0.1)",
      }}
    >
      <h3 style={{ margin: "0 0 12px 0", color, fontSize: "16px" }}>{title}</h3>
      <div
        style={{
          fontSize: "20px",
          fontWeight: "600",
          fontFamily: "'Noto Sans Devanagari', sans-serif",
          lineHeight: "1.6",
        }}
      >
        {content}
      </div>
    </div>
  );
}

export default App;
