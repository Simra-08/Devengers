import { useState } from "react";
import { fetchDailySummary } from "../api.js";

export default function SummarySection() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);

  async function handleGenerate() {
    setLoading(true);
    try {
      const data = await fetchDailySummary();
      setSummary(data);
    } catch (error) {
      console.error(error);
      setSummary({ summary: "Unable to load summary. Is the backend running?" });
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="summary-section">
      <div className="summary-header">
        <h2>AI Daily Brief</h2>
        <button className="summary-button" onClick={handleGenerate} disabled={loading}>
          {loading ? "Reading your desk..." : "✨ Generate AI Summary"}
        </button>
      </div>

      <div className="ai-summary">
        {!summary && <div>Your AI daily brief will appear here.</div>}

        {summary && (
          <div>
            <div>{summary.summary}</div>

            {summary.top_priority && (
              <div className="summary-item">
                <span className="label">Top priority</span>
                <span>{summary.top_priority}</span>
              </div>
            )}

            {summary.recommendation && (
              <div className="summary-item">
                <span className="label">Recommendation</span>
                <span>{summary.recommendation}</span>
              </div>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
