import { analyze_text } from "../api/AnalyzeClient.ts";
import type { AnalysisState, AnalyzeResult } from "../api/AnalyzeResult.ts";
import { capture_passage } from "./ExtensionBridge.ts";
import { show_page_warning } from "./PageWarning.ts";

export function is_mock_result(result: AnalyzeResult) {
    return /^mock result\b/i.test(result.assessment.trim());
}

export function should_warn(result: AnalyzeResult) {
    return !is_mock_result(result) && result.sources.length > 0
        && ["RELEVANT_FACT_CHECK", "RELATED_FACT_CHECK", "CONFLICTING_EVIDENCE"].includes(result.status);
}

export async function run_popup_analysis(endpoint: string, dependencies = {
    capture: capture_passage, analyze: analyze_text, warn: show_page_warning,
}): Promise<AnalysisState> {
    let captured: Awaited<ReturnType<typeof capture_passage>>;
    try {
        captured = await dependencies.capture();
    } catch {
        return { kind: "error", message: "ClearVote cannot read this tab. Open a public article and try again." };
    }
    if (!captured.text) {
        return { kind: "error", message: "No readable article passage was found on this page." };
    }

    const signal = AbortSignal.timeout(15000);
    const state = await dependencies.analyze(captured.text, { endpoint, signal });
    if (signal.aborted) {
        return { kind: "error", message: "Analysis timed out. Try again later." };
    }
    if ("result" in state && should_warn(state.result)) {
        void dependencies.warn(captured.target).catch(() => {});
    }
    return state;
}
