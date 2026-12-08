import { use } from "react";
import type { AnalysisState } from "../api/AnalyzeResult.ts";
import { ResultState } from "../components";

export default function ResultsScreen({ pending }: { pending: Promise<AnalysisState> }) {
    return (
        <main>
            <h1>ClearVote results</h1>
            <ResultState state={use(pending)} />
        </main>
    );
}
