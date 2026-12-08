import { use } from "react";

import type { AnalysisState } from "../api/AnalyzeResult.ts";
import ResultsDetails from "../components/ResultsDetails.tsx";

export default function ResultsScreen({ pending }: { pending: Promise<AnalysisState> }) {
    return <ResultsDetails state={use(pending)} />;
}
