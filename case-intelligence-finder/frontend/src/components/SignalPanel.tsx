// frontend/src/components/SignalPanel.tsx

import type { ExtractedSignals } from "../types";

interface SignalPanelProps {
  signals: ExtractedSignals;
  summary: string;
}

function Tag({ label, color }: { label: string; color: string }) {
  return (
    <span className={`inline-block text-xs px-2 py-0.5 rounded-full font-medium ${color} mr-1 mb-1`}>
      {label}
    </span>
  );
}

export default function SignalPanel({ signals, summary }: SignalPanelProps) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5 space-y-4">
      <h2 className="text-lg font-semibold text-gray-800">
        🧠 Extracted Signals &amp; Triage Summary
      </h2>

      {/* Triage Summary */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <p className="text-sm font-semibold text-blue-800 mb-1">Triage Summary</p>
        <p className="text-sm text-blue-900 leading-relaxed">{summary}</p>
      </div>

      {/* Signal grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Component</p>
          <p className="font-medium text-gray-900">{signals.component}</p>
        </div>
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Version</p>
          <p className="font-medium text-gray-900">{signals.product_version}</p>
        </div>
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Environment</p>
          <p className="font-medium text-gray-900">{signals.environment}</p>
        </div>
      </div>

      <div>
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Symptoms</p>
        <div className="flex flex-wrap">
          {signals.symptoms.map((s) => (
            <Tag key={s} label={s} color="bg-purple-100 text-purple-800" />
          ))}
          {signals.symptoms.length === 0 && (
            <span className="text-xs text-gray-400 italic">None extracted</span>
          )}
        </div>
      </div>

      {signals.error_signatures.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Error Signatures</p>
          <div className="flex flex-wrap">
            {signals.error_signatures.map((e) => (
              <Tag key={e} label={e} color="bg-red-100 text-red-800" />
            ))}
          </div>
        </div>
      )}

      {signals.recent_changes.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Recent Changes</p>
          <div className="flex flex-wrap">
            {signals.recent_changes.map((c) => (
              <Tag key={c} label={c} color="bg-yellow-100 text-yellow-800" />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
