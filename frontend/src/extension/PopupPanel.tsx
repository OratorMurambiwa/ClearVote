import { useEffect, useRef, useState } from "react";

import type { AnalysisState } from "../api/AnalyzeResult.ts";
import { Button, ResultState } from "../components";
import { open_result } from "./ExtensionBridge.ts";
import { run_popup_analysis } from "./PopupAnalysis.ts";
import "../styles/global.css";
import "./popup.css";

import { ALLOW_MOCK_ANALYSIS, ANALYSIS_ENDPOINT } from "../api/RuntimeEnvironment.ts";

export default function PopupPanel() {
    const [state, set_state] = useState<AnalysisState | null>(null);
    const [opening, set_opening] = useState(false);
    const [opening_error, set_opening_error] = useState(false);
    const in_progress = useRef(false);
    const analyze_button = useRef<HTMLButtonElement>(null);
    const outcome_panel = useRef<HTMLElement>(null);

    useEffect(() => {
        if (state && state.kind !== "loading") outcome_panel.current?.focus();
    }, [state]);

    const result = state && "result" in state ? state.result : null;

    async function analyze() {
        if (in_progress.current) return;
        in_progress.current = true;
        set_opening_error(false);
        set_state({ kind: "loading" });
        try {
            set_state(await run_popup_analysis(ANALYSIS_ENDPOINT, undefined, ALLOW_MOCK_ANALYSIS));
        } catch {
            set_state({ kind: "error", message: "ClearVote could not complete this analysis." });
        } finally {
            in_progress.current = false;
        }
    }

    async function learn_more() {
        if (!result || in_progress.current) return;
        in_progress.current = true;
        set_opening(true);
        set_opening_error(false);
        try {
            await open_result(result);
        } catch {
            set_opening_error(true);
        } finally {
            set_opening(false);
            in_progress.current = false;
        }
    }

    function dismiss() {
        set_state(null);
        set_opening_error(false);
        analyze_button.current?.focus();
    }

    return (
        <main className="clearvote-popup">
            <h1>ClearVote</h1>
            <p className="clearvote-muted">
                Analyze sends a short public passage to ClearVote. The backend may look up an extracted claim with a fact-check provider.
            </p>
            <div className="clearvote-popup-actions">
                <Button ref={analyze_button} onClick={analyze} disabled={opening || state?.kind === "loading"}>
                    Analyze
                </Button>
                {state && state.kind !== "loading" && (
                    <Button variant="secondary" onClick={dismiss} disabled={opening}>Dismiss</Button>
                )}
            </div>
            {state && (
                <section ref={outcome_panel} tabIndex={-1} aria-label="Analysis status">
                    <ResultState state={state} on_retry={analyze} />
                </section>
            )}
            {result && <Button onClick={learn_more} disabled={opening}>Learn More</Button>}
            {opening_error && <p role="alert">The results page could not open. Try Learn More again.</p>}
        </main>
    );
}
