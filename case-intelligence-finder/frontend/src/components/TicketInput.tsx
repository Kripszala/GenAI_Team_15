// frontend/src/components/TicketInput.tsx

import { useState } from "react";

interface TicketInputProps {
  onSubmit: (
    ticketId: string,
    description: string,
    version: string,
    component?: string,
    severity?: string
  ) => void;
  loading: boolean;
}

const VERSIONS = ["v4.1", "v4.2", "v4.3", "unknown"];
const COMPONENTS = ["Gateway", "Auth", "Reporting", "Batch Worker", "unknown"];
const SEVERITIES = ["1 – Critical", "2 – High", "3 – Medium", "4 – Low"];

export default function TicketInput({ onSubmit, loading }: TicketInputProps) {
  const [ticketId, setTicketId] = useState("CASE-9104");
  const [description, setDescription] = useState("");
  const [version, setVersion] = useState("v4.2");
  const [component, setComponent] = useState("");
  const [severity, setSeverity] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!description.trim()) return;
    onSubmit(ticketId, description, version, component, severity.split(" ")[0]);
  };

  const fillScenario = (scenario: number) => {
    switch (scenario) {
      case 1:
        setDescription(
          "Our nightly reports are hanging during export after last night's gateway upgrade to v4.2. " +
          "Jobs stall at around 80% with timeout warnings in the logs, but CPU and memory look normal."
        );
        setVersion("v4.2");
        setComponent("Gateway");
        break;
      case 2:
        setDescription(
          "We're seeing the exact same batch sync hang issue that another team reported — jobs freeze at 80% " +
          "with timeout warnings. This started right after the v4.2 upgrade and is blocking our nightly ETL."
        );
        setVersion("v4.2");
        setComponent("Batch Worker");
        break;
      case 3:
        setDescription(
          "Our batch sync jobs are stalling with timeout errors. We're on v4.3 and upgraded from v4.1 two weeks ago. " +
          "The older cases we found online mention an 80% stall but we can't tell if those apply to us."
        );
        setVersion("v4.3");
        setComponent("Gateway");
        break;
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
      <h2 className="text-lg font-semibold text-gray-800 mb-4">New Ticket Triage</h2>

      {/* Quick scenario buttons */}
      <div className="flex gap-2 mb-4 flex-wrap">
        <span className="text-xs text-gray-500 self-center">Quick test:</span>
        {[
          { n: 1, label: "Scenario 1 · Historical + Playbook" },
          { n: 2, label: "Scenario 2 · Active Incident" },
          { n: 3, label: "Scenario 3 · Version Mismatch" },
        ].map(({ n, label }) => (
          <button
            key={n}
            onClick={() => fillScenario(n)}
            className="text-xs px-3 py-1 rounded-full bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100 transition-colors"
          >
            {label}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Ticket ID</label>
            <input
              type="text"
              value={ticketId}
              onChange={(e) => setTicketId(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
              placeholder="CASE-9104"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Product Version</label>
            <select
              value={version}
              onChange={(e) => setVersion(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
            >
              {VERSIONS.map((v) => (
                <option key={v} value={v}>{v}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Component (optional)</label>
            <select
              value={component}
              onChange={(e) => setComponent(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
            >
              <option value="">Auto-detect</option>
              {COMPONENTS.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">
            Customer Problem Description <span className="text-red-500">*</span>
          </label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={4}
            required
            className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 resize-none"
            placeholder="Describe the customer's problem in plain English…"
          />
        </div>

        <div className="flex items-center gap-4">
          <div className="flex-1">
            <label className="block text-xs font-medium text-gray-600 mb-1">Severity (optional)</label>
            <select
              value={severity}
              onChange={(e) => setSeverity(e.target.value)}
              className="border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
            >
              <option value="">Select…</option>
              {SEVERITIES.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
          <button
            type="submit"
            disabled={loading || !description.trim()}
            className={`px-6 py-2 rounded-lg font-semibold text-sm transition-colors ${
              loading || !description.trim()
                ? "bg-gray-200 text-gray-400 cursor-not-allowed"
                : "bg-blue-700 text-white hover:bg-blue-800"
            }`}
          >
            {loading ? (
              <span className="flex items-center gap-2">
                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                </svg>
                Analyzing…
              </span>
            ) : (
              "Run Triage"
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
