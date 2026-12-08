import { useState } from "react";
import type { FormEvent } from "react";

import { analyze_text } from "./api/AnalyzeClient.ts";
import type { AnalysisState } from "./api/AnalyzeResult.ts";
import { ALLOW_MOCK_ANALYSIS, ANALYSIS_ENDPOINT } from "./api/RuntimeEnvironment.ts";
import { Button } from "./components";
import ResultsDetails from "./components/ResultsDetails.tsx";
import "./extension/results.css";
import "./styles/public-analysis.css";

export default function App() {
    const [text, set_text] = useState("");
    const [state, set_state] = useState<AnalysisState | null>(null);
    const loading = state?.kind === "loading";

    async function submit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (loading || !text.trim()) return;
        set_state({ kind: "loading" });
        const signal = AbortSignal.timeout(15000);
        const result = await analyze_text(text, {
            endpoint: ANALYSIS_ENDPOINT, allow_mock: ALLOW_MOCK_ANALYSIS, signal,
        });
        set_state(signal.aborted ? { kind: "error", message: "Analysis timed out. Try again later." } : result);
    }

    return (
        <main>
            <section className="clearvote-results clearvote-public-analysis" aria-labelledby="public-title">
                <h1 id="public-title">ClearVote</h1>
                <form onSubmit={submit} className="clearvote-public-form">
                    <label htmlFor="public-passage">Short public passage</label>
                    <p id="public-help" className="clearvote-muted">Leave out private messages, account data, and personal information.</p>
                    <textarea id="public-passage" aria-describedby="public-help" maxLength={5000} rows={5}
                        value={text} onChange={(event) => set_text(event.target.value)} required />
                    <Button type="submit" disabled={loading || !text.trim()}>Analyze</Button>
                </form>
            </section>
            {state && <ResultsDetails state={state} embedded />}
        </main>
    );
}
