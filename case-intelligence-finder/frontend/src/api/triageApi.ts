// frontend/src/api/triageApi.ts

import axios from "axios";
import type { TriageRequest, TriageResponse, FeedbackRequest, FeedbackResponse } from "../types";

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 60_000, // LLM calls can take up to 60s
});

/**
 * Submit a triage request and get ranked precedent cards + signals.
 */
export async function triageTicket(request: TriageRequest): Promise<TriageResponse> {
  const { data } = await api.post<TriageResponse>("/api/triage", request);
  return data;
}

/**
 * Submit TSR feedback for a specific precedent card.
 */
export async function submitFeedback(request: FeedbackRequest): Promise<FeedbackResponse> {
  const { data } = await api.post<FeedbackResponse>("/api/feedback", request);
  return data;
}
