// frontend/src/components/PrecedentCard.tsx

import { useState } from "react";
import type { PrecedentCard as PCard } from "../types";
import FeedbackButtons from "./FeedbackButtons";

const badgeColor: Record<string, string> = {
  past_case:   "bg-purple-100 text-purple-800",
  active_case: "bg-red-100 text-red-800",
  bug:         "bg-orange-100 text-orange-800",
  playbook:    "bg-green-100 text-green-800",
};

const badgeLabel: Record<string, string> = {
  past_case:   "PAST CASE",
  active_case: "ACTIVE CASE",
  bug:         "KNOWN BUG",
  playbook:    "PLAYBOOK",
};

interface PrecedentCardProps {
  card: PCard;
  ticketId: string;
}

export default function PrecedentCard({ card, ticketId }: PrecedentCardProps) {
  const [expanded, setExpanded] = useState(false);

  const confidenceColor =
    card.confidence_label === "High"
      ? "text-green-600"
      : card.confidence_label === "Medium"
      ? "text-yellow-600"
      : "text-red-500";

  return (
    <div className="border rounded-xl p-4 bg-white shadow-sm mb-3 transition-all">
      {/* Header row */}
      <div className="flex justify-between items-start mb-2 gap-2">
        <span
          className={`text-xs font-semibold px-2 py-0.5 rounded-full whitespace-nowrap ${
            badgeColor[card.source_type] ?? "bg-gray-100 text-gray-700"
          }`}
        >
          {badgeLabel[card.source_type] ?? card.source_type.toUpperCase()}
        </span>
        <div className="flex items-center gap-2 flex-wrap justify-end">
          {!card.version_match && (
            <span className="text-xs text-yellow-600 bg-yellow-50 px-2 py-0.5 rounded-full whitespace-nowrap">
              ⚠ Version Mismatch
            </span>
          )}
          {card.source_type === "active_case" && (
            <span className="text-xs text-red-600 bg-red-50 px-2 py-0.5 rounded-full whitespace-nowrap animate-pulse">
              🔴 Active Incident
            </span>
          )}
          <span className={`text-xs font-bold ${confidenceColor}`}>
            {card.confidence_label} ({(card.relevance_score * 100).toFixed(0)}%)
          </span>
        </div>
      </div>

      {/* Title */}
      <h3 className="font-semibold text-gray-900 mb-1 text-sm leading-snug">
        {card.id} — {card.title}
      </h3>

      {/* Why matched */}
      <p className="text-xs text-gray-500 italic mb-2">
        <span className="font-medium not-italic text-gray-600">Why matched:</span>{" "}
        {card.why_matched}
      </p>

      {/* Version warning */}
      {card.version_warning && (
        <div className="text-xs text-yellow-700 bg-yellow-50 border border-yellow-200 rounded p-2 mb-2">
          {card.version_warning}
        </div>
      )}

      {/* Key steps */}
      {card.key_steps.length > 0 && (
        <div className="mt-2">
          <button
            onClick={() => setExpanded((v) => !v)}
            className="text-xs font-semibold text-gray-700 mb-1 flex items-center gap-1 hover:text-blue-700"
          >
            {expanded ? "▾" : "▸"} Next Steps ({card.key_steps.length})
          </button>
          {expanded && (
            <ol className="list-decimal list-inside text-xs text-gray-700 space-y-1 pl-1">
              {card.key_steps.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
          )}
        </div>
      )}

      {/* Resolution status */}
      <div className="mt-2 flex items-center gap-2">
        <span className="text-xs text-gray-400">
          Status:{" "}
          <span className="font-medium text-gray-600">{card.resolution_status}</span>
        </span>
      </div>

      {/* Feedback */}
      <FeedbackButtons ticketId={ticketId} itemId={card.id} />
    </div>
  );
}
