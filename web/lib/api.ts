import type { PipelineResult } from "@/lib/types";

const API_URL = process.env.PYTHON_API_URL ?? "http://localhost:8000";
const DATA_SOURCE = process.env.PYTHON_DATA_SOURCE ?? "stooq";
const TIMEOUT_MS = Number(process.env.PYTHON_SCAN_TIMEOUT_MS ?? "45000");
const DEFAULT_SYMBOLS = (process.env.PYTHON_SYMBOLS ?? "")
  .split(",")
  .map((s) => s.trim().toUpperCase())
  .filter(Boolean);
const DEFAULT_LIMIT = Number(process.env.PYTHON_LIMIT ?? "260");

export async function fetchScan(): Promise<PipelineResult> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), TIMEOUT_MS);

  let response: Response;
  try {
    const payload: { data_source: string; limit: number; symbols?: string[] } = {
      data_source: DATA_SOURCE,
      limit: DEFAULT_LIMIT,
    };
    if (DEFAULT_SYMBOLS.length > 0) {
      payload.symbols = DEFAULT_SYMBOLS;
    }

    response = await fetch(`${API_URL}/scan`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store",
      signal: controller.signal,
    });
  } finally {
    clearTimeout(timeout);
  }

  if (!response.ok) {
    let detail = "";
    try {
      const payload = (await response.json()) as { detail?: string };
      detail = payload.detail ?? "";
    } catch {
      detail = "";
    }
    throw new Error(`Scan request failed: ${response.status}${detail ? ` - ${detail}` : ""}`);
  }

  return response.json();
}
