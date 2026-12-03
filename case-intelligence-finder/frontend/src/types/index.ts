// frontend/src/types/index.ts

export interface ExtractedSignals {
  symptoms: string[];
  component: string;
  product_version: string;
  environment: string;
  recent_changes: string[];
  error_signatures: string[];
}

export interface PrecedentCard {
  id: string;
  source_type: "past_case" | "active_case" | "bug" | "playbook";
  title: string;
  relevance_score: number;       // 0.0–1.0
  confidence_label: "High" | "Medium" | "Low";
  why_matched: string;
  version_match: boolean;
  version_warning: string | null;
  resolution_status: string;
  key_steps: string[];
  source_link: string | null;
}

export interface TriageResponse {
  ticket_id: string;
  extracted_signals: ExtractedSignals;
  past_cases: PrecedentCard[];
  active_cases: PrecedentCard[];
  bugs: PrecedentCard[];
  playbooks: PrecedentCard[];
  triage_summary: string;
}

export interface TriageRequest {
  ticket_id: string;
  customer_description: string;
  product_version?: string;
  component?: string;
  severity?: string;
}

export interface FeedbackRequest {
  ticket_id: string;
  item_id: string;
  feedback_type: "confirmed_fix" | "not_helpful" | "flag_gap" | "link_duplicate";
  notes?: string;
}

export interface FeedbackResponse {
  status: "success" | "error";
  message: string;
}
