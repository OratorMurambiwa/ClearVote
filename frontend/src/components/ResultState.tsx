import type { AnalysisState, ResultStatus } from "../api/AnalyzeResult.ts";
import Button from "./Button.tsx";
import Card from "./Card.tsx";
import ErrorState from "./ErrorState.tsx";
import LoadingState from "./LoadingState.tsx";
import StatusBadge from "./StatusBadge.tsx";

const PRESENTATIONS = {
    RELEVANT_FACT_CHECK: {
        label: "Relevant fact check",
        guidance: "Read the publisher’s review and check whether it addresses this claim.",
        tone: "neutral",
    },
    RELATED_FACT_CHECK: {
        label: "Related fact check",
        guidance: "The available review addresses a related claim. Its assessment may apply only to that claim.",
        tone: "neutral",
    },
    SUPPORTING_EVIDENCE: {
        label: "Supporting evidence",
        guidance: "The sources support this claim within the scope they cover.",
        tone: "success",
    },
    CONFLICTING_EVIDENCE: {
        label: "Conflicting evidence",
        guidance: "Available evidence conflicts with the claim or sources disagree. Review the sources and their context.",
        tone: "warning",
    },
    NOT_ENOUGH_EVIDENCE: {
        label: "Not enough evidence",
        guidance: "The available evidence leaves this claim unresolved.",
        tone: "neutral",
    },
    NO_CHECKABLE_CLAIM: {
        label: "No checkable claim",
        guidance: "ClearVote could not identify a specific factual assertion to verify in this passage.",
        tone: "neutral",
    },
    VERIFICATION_UNAVAILABLE: {
        label: "Verification unavailable",
        guidance: "ClearVote could not complete verification. You can try again later.",
        tone: "error",
    },
} as const satisfies Record<ResultStatus, { label: string; guidance: string; tone: string }>;

interface ResultStateProps {
    state: AnalysisState;
    on_retry?: () => void;
}

export default function ResultState({ state, on_retry }: ResultStateProps) {
    if (state.kind === "loading") return <LoadingState />;
    if (state.kind === "error") return <ErrorState message={state.message} on_retry={on_retry} />;

    const { label, guidance, tone } = PRESENTATIONS[state.result.status];
    return (
        <Card className="clearvote-result-state">
            <div role="status">
                <StatusBadge label={label} status={tone} />
                <p className="clearvote-result-assessment">{state.result.assessment}</p>
                <p className="clearvote-muted">{guidance}</p>
            </div>
            {state.result.status === "VERIFICATION_UNAVAILABLE" && on_retry && (
                <Button onClick={on_retry}>Try again</Button>
            )}
        </Card>
    );
}
