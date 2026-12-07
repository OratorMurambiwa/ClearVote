import { is_mock_result, parse_result } from "./AnalyzeResult.ts";
import type { AnalysisState } from "./AnalyzeResult.ts";

const ERROR_MESSAGES = {
    INVALID_REQUEST: "Enter a passage to analyze.",
    TEXT_TOO_LONG: "Select a shorter passage to analyze.",
    ANALYSIS_FAILED: "ClearVote could not complete this analysis.",
    SERVICE_UNAVAILABLE: "Analysis is temporarily unavailable. Try again later.",
} as const;

interface AnalyzeOptions {
    endpoint: string;
    allow_mock?: boolean;
    signal?: AbortSignal;
    on_loading?: (state: Extract<AnalysisState, { kind: "loading" }>) => void;
    fetcher?: typeof fetch;
}

export async function analyze_text(
    text: string,
    { endpoint, allow_mock = false, signal, on_loading, fetcher = fetch }: AnalyzeOptions,
): Promise<AnalysisState> {
    const passage = text.trim().replace(/\s+/gu, " ");
    if (!passage) {
        return { kind: "error", code: "INVALID_REQUEST", message: ERROR_MESSAGES.INVALID_REQUEST };
    }
    if (Array.from(passage).length > 5000) {
        return { kind: "error", code: "TEXT_TOO_LONG", message: ERROR_MESSAGES.TEXT_TOO_LONG };
    }

    on_loading?.({ kind: "loading" });
    try {
        const response = await fetcher(endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: passage }),
            signal,
            credentials: "omit",
            cache: "no-store",
            redirect: "error",
        });
        const payload: unknown = await response.json().catch(() => null);
        if (response.ok) {
            const state = parse_result(payload);
            if (!allow_mock && "result" in state && is_mock_result(state.result)) {
                return { kind: "error", message: "The backend returned development data." };
            }
            return state;
        }

        const code = payload && typeof payload === "object" && "error" in payload
            ? payload.error
            : undefined;
        if (typeof code === "string" && Object.hasOwn(ERROR_MESSAGES, code)) {
            return { kind: "error", code, message: ERROR_MESSAGES[code as keyof typeof ERROR_MESSAGES] };
        }
        return {
            kind: "error",
            message: [429, 503, 504].includes(response.status)
                ? ERROR_MESSAGES.SERVICE_UNAVAILABLE
                : ERROR_MESSAGES.ANALYSIS_FAILED,
        };
    } catch {
        return {
            kind: "error",
            message: signal?.aborted ? "Analysis was canceled." : "Could not reach ClearVote.",
        };
    }
}
