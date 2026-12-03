// frontend/src/components/FeedbackButtons.tsx

import { useState } from "react";
import { submitFeedback } from "../api/triageApi";

interface FeedbackButtonsProps {
  ticketId: string;
  itemId: string;
}

type FeedbackType = "confirmed_fix" | "not_helpful" | "flag_gap" | "link_duplicate";

const BUTTONS: { type: FeedbackType; label: string; classes: string }[] = [
  {
    type: "confirmed_fix",
    label: "✓ Confirmed Fix",
    classes: "bg-green-50 text-green-700 border-green-200 hover:bg-green-100",
  },
  {
    type: "link_duplicate",
    label: "⇔ Link Duplicate",
    classes: "bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-100",
  },
  {
    type: "flag_gap",
    label: "⚑ Flag Gap",
    classes: "bg-red-50 text-red-700 border-red-200 hover:bg-red-100",
  },
];

export default function FeedbackButtons({ ticketId, itemId }: FeedbackButtonsProps) {
  const [submitted, setSubmitted] = useState<FeedbackType | null>(null);
  const [sending, setSending] = useState(false);

  const handleFeedback = async (type: FeedbackType) => {
    if (sending || submitted) return;
    setSending(true);
    try {
      await submitFeedback({ ticket_id: ticketId, item_id: itemId, feedback_type: type });
      setSubmitted(type);
    } catch {
      // silent fail — feedback is non-critical
    } finally {
      setSending(false);
    }
  };

  if (submitted) {
    return (
      <p className="mt-2 text-xs text-green-600 font-medium">
        ✓ Feedback recorded: <span className="italic">{submitted.replace("_", " ")}</span>
      </p>
    );
  }

  return (
    <div className="mt-2 flex gap-1.5 flex-wrap">
      {BUTTONS.map(({ type, label, classes }) => (
        <button
          key={type}
          onClick={() => handleFeedback(type)}
          disabled={sending}
          className={`text-xs px-2.5 py-1 border rounded transition-colors ${classes} ${
            sending ? "opacity-50 cursor-not-allowed" : ""
          }`}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
