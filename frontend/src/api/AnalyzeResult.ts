const RESULT_STATES = {
    RELEVANT_FACT_CHECK: "success",
    RELATED_FACT_CHECK: "success",
    SUPPORTING_EVIDENCE: "success",
    CONFLICTING_EVIDENCE: "conflicting-evidence",
    NOT_ENOUGH_EVIDENCE: "no-evidence",
    NO_CHECKABLE_CLAIM: "no-checkable-claim",
    VERIFICATION_UNAVAILABLE: "verification-unavailable",
} as const;

type ResultStatus = keyof typeof RESULT_STATES;
type ResultKind = typeof RESULT_STATES[ResultStatus];

interface EvidenceSource {
    url: string;
    title?: string | null;
    publisher?: string | null;
    published_date?: string | null;
    snippet?: string | null;
}

export interface AnalyzeResult {
    claim: string | null;
    status: ResultStatus;
    assessment: string;
    explanation: string;
    sources: EvidenceSource[];
}

export type AnalysisState =
    | { kind: "loading" }
    | { kind: ResultKind; result: AnalyzeResult }
    | { kind: "error"; message: string; code?: string };

function is_object(value: unknown): value is Record<string, unknown> {
    return typeof value === "object" && value !== null && !Array.isArray(value);
}

function is_source(value: unknown): value is EvidenceSource {
    if (!is_object(value) || typeof value.url !== "string") return false;
    try {
        const url = new URL(value.url);
        if (!["http:", "https:"].includes(url.protocol) || url.username || url.password) {
            return false;
        }
    } catch {
        return false;
    }
    return ["title", "publisher", "published_date", "snippet"].every((key) =>
        value[key] === undefined || value[key] === null || typeof value[key] === "string"
    );
}

export function parse_result(value: unknown): AnalysisState {
    if (
        !is_object(value)
        || (value.claim !== null && typeof value.claim !== "string")
        || typeof value.status !== "string"
        || !Object.hasOwn(RESULT_STATES, value.status)
        || typeof value.assessment !== "string"
        || typeof value.explanation !== "string"
        || !Array.isArray(value.sources)
        || !value.sources.every(is_source)
    ) {
        return { kind: "error", message: "ClearVote received an invalid analysis result." };
    }
    const status = value.status as ResultStatus;
    return {
        kind: RESULT_STATES[status],
        result: {
            claim: value.claim as string | null,
            status,
            assessment: value.assessment,
            explanation: value.explanation,
            sources: value.sources,
        },
    };
}
