import { useState } from "react";
import { api } from "./api";

export default function PaperTopics({ paper, token, onUpdate }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function generateTags() {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      onUpdate(await api.extractPaperTopics(paper.id, token));
    } catch (err) {
      setError(err.name === "TimeoutError" ? "Tagging took too long. Try again." : err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="paper-topics">
      {paper.topics?.length > 0 ? (
        <ul className="chips" aria-label="AI-generated topic tags">
          {paper.topics.map((topic) => <li className="chip" key={topic}>{topic}</li>)}
        </ul>
      ) : (
        <>
          <p role="status">{error || paper.tagging_error || "No topic tags yet."}</p>
          <button className="paper-open" type="button" onClick={generateTags} disabled={busy}>
            {busy ? "Generating tags…" : "Generate tags"}
          </button>
        </>
      )}
    </div>
  );
}
