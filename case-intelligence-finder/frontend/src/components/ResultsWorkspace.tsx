// frontend/src/components/ResultsWorkspace.tsx

import PrecedentCard from "./PrecedentCard";
import type { TriageResponse, PrecedentCard as PCard } from "../types";

interface Category {
  key: keyof Pick<TriageResponse, "active_cases" | "bugs" | "playbooks" | "past_cases">;
  label: string;
  borderColor: string;
  emptyMessage: string;
}

const CATEGORIES: Category[] = [
  {
    key: "active_cases",
    label: "🔴 Active Current Cases",
    borderColor: "border-red-400",
    emptyMessage: "No active concurrent incidents found.",
  },
  {
    key: "bugs",
    label: "🟠 Known Engineering Bugs",
    borderColor: "border-orange-400",
    emptyMessage: "No matching engineering bugs found.",
  },
  {
    key: "playbooks",
    label: "🟢 Recommended Playbooks",
    borderColor: "border-green-400",
    emptyMessage: "No matching playbooks found.",
  },
  {
    key: "past_cases",
    label: "🟣 Past Resolved Cases",
    borderColor: "border-purple-400",
    emptyMessage: "No matching resolved cases found.",
  },
];

interface ResultsWorkspaceProps {
  result: TriageResponse;
}

export default function ResultsWorkspace({ result }: ResultsWorkspaceProps) {
  const totalMatches =
    result.past_cases.length +
    result.active_cases.length +
    result.bugs.length +
    result.playbooks.length;

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-gray-800">
          Precedent Results
        </h2>
        <span className="text-xs bg-gray-100 text-gray-600 px-3 py-1 rounded-full">
          {totalMatches} match{totalMatches !== 1 ? "es" : ""} found
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {CATEGORIES.map(({ key, label, borderColor, emptyMessage }) => {
          const cards = result[key] as PCard[];
          return (
            <div
              key={key}
              className={`border-t-4 ${borderColor} rounded-xl bg-white shadow-sm p-4`}
            >
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-bold text-gray-800 text-sm">{label}</h3>
                <span className="text-xs text-gray-400">{cards.length} result{cards.length !== 1 ? "s" : ""}</span>
              </div>

              {cards.length === 0 ? (
                <p className="text-sm text-gray-400 italic">{emptyMessage}</p>
              ) : (
                cards.map((card) => (
                  <PrecedentCard
                    key={card.id}
                    card={card}
                    ticketId={result.ticket_id}
                  />
                ))
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
