// frontend/src/App.tsx

import { useState } from "react";
import TicketInput from "./components/TicketInput";
import SignalPanel from "./components/SignalPanel";
import ResultsWorkspace from "./components/ResultsWorkspace";
import { triageTicket } from "./api/triageApi";
import type { TriageResponse } from "./types";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<TriageResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (
    ticketId: string,
    description: string,
    version: string,
    component?: string,
    severity?: string
  ) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await triageTicket({
        ticket_id: ticketId,
        customer_description: description,
        product_version: version || undefined,
        component: component || undefined,
        severity: severity || undefined,
      });
      setResult(data);
    } catch (err: unknown) {
      const msg =
        err instanceof Error
          ? err.message
          : "An unexpected error occurred. Please check the backend is running.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-blue-900 text-white px-6 py-4 shadow-md">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold tracking-tight">
              🔍 Case Intelligence &amp; Precedent Finder
            </h1>
            <p className="text-blue-200 text-sm mt-0.5">
              AI-assisted triage for Technical Support Representatives
            </p>
          </div>
          <span className="text-xs bg-blue-700 px-3 py-1 rounded-full font-mono">
            v1.0 · Gemini 1.5 Pro
          </span>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-6 py-6">
        <TicketInput onSubmit={handleSubmit} loading={loading} />

        {error && (
          <div className="mt-4 bg-red-50 border border-red-200 text-red-700 rounded-xl p-4 text-sm">
            <strong>Error:</strong> {error}
          </div>
        )}

        {result && (
          <div className="mt-6 space-y-6">
            <SignalPanel
              signals={result.extracted_signals}
              summary={result.triage_summary}
            />
            <ResultsWorkspace result={result} />
          </div>
        )}
      </main>
    </div>
  );
}
