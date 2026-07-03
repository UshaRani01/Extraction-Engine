import { useEffect, useMemo, useState } from "react";
import { listRuns, verifyDocuments } from "./api";

function StatCard({ label, value, tone = "neutral" }) {
  return (
    <div className={`stat-card ${tone}`}>
      <p>{label}</p>
      <h3>{value}</h3>
    </div>
  );
}

function App() {
  const [invoice, setInvoice] = useState(null);
  const [purchaseOrder, setPurchaseOrder] = useState(null);
  const [deliveryNote, setDeliveryNote] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [runs, setRuns] = useState([]);

  const mismatchTone = useMemo(() => {
    const v = result?.result?.mismatch_percentage ?? 0;
    if (v > 40) return "danger";
    if (v > 15) return "warn";
    return "ok";
  }, [result]);

  async function refreshRuns() {
    try {
      const data = await listRuns();
      setRuns(data);
    } catch {
      // Keep silent for first-load convenience.
    }
  }

  useEffect(() => {
    refreshRuns();
  }, []);

  async function onSubmit(e) {
    e.preventDefault();
    setError("");
    if (!invoice || !purchaseOrder || !deliveryNote) {
      setError("Please upload invoice, purchase order, and delivery note files.");
      return;
    }

    setLoading(true);
    try {
      const data = await verifyDocuments({ invoice, purchaseOrder, deliveryNote });
      setResult(data);
      await refreshRuns();
    } catch (err) {
      setError(err.message || "Processing failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page-shell">
      <div className="grain" />
      <header className="hero">
        <div>
          <h1>Enterprise AP Verifier</h1>
          <p>AI Agent for Invoice, PO, and Delivery Note reconciliation with OCR + RAG.</p>
        </div>
        <span className="badge">LangGraph Pipeline</span>
      </header>

      <main className="grid">
        <section className="panel upload-panel">
          <h2>Upload Documents</h2>
          <form onSubmit={onSubmit}>
            <label>
              Invoice
              <input type="file" accept=".pdf,image/*" onChange={(e) => setInvoice(e.target.files?.[0] || null)} />
            </label>
            <label>
              Purchase Order
              <input type="file" accept=".pdf,image/*" onChange={(e) => setPurchaseOrder(e.target.files?.[0] || null)} />
            </label>
            <label>
              Delivery Note
              <input type="file" accept=".pdf,image/*" onChange={(e) => setDeliveryNote(e.target.files?.[0] || null)} />
            </label>
            <button disabled={loading} type="submit">
              {loading ? "Processing..." : "Run Verification"}
            </button>
          </form>
          {error ? <p className="error">{error}</p> : null}
        </section>

        <section className="panel stats-panel">
          <h2>AI Summary</h2>
          <div className="stats-grid">
            <StatCard
              label="AI Confidence"
              value={result ? `${Math.round((result.result.confidence || 0) * 100)}%` : "-"}
              tone="ok"
            />
            <StatCard
              label="Mismatch %"
              value={result ? `${result.result.mismatch_percentage.toFixed(1)}%` : "-"}
              tone={mismatchTone}
            />
            <StatCard
              label="Processing Time"
              value={result ? `${result.processing_time_ms} ms` : "-"}
              tone="neutral"
            />
            <StatCard label="Status" value={result ? result.status : "Idle"} tone={result?.result?.is_valid ? "ok" : "warn"} />
          </div>
        </section>

        <section className="panel report-panel">
          <h2>Validation Report</h2>
          {result ? (
            <>
              <p className="report-meta">Run: {result.run_id}</p>
              <pre>{result.report_markdown}</pre>
            </>
          ) : (
            <p className="placeholder">Run a verification to view the report.</p>
          )}
        </section>

        <section className="panel runs-panel">
          <h2>Recent Runs</h2>
          {runs.length === 0 ? (
            <p className="placeholder">No runs yet.</p>
          ) : (
            <ul>
              {runs.slice(0, 10).map((run) => (
                <li key={run.run_id}>
                  <strong>{run.run_id.slice(0, 8)}</strong>
                  <span>{new Date(run.processed_at).toLocaleString()}</span>
                  <span>{run.result.mismatch_percentage.toFixed(1)}% mismatch</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
