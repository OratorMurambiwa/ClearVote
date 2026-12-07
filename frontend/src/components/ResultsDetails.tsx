import type { AnalysisState } from "../api/AnalyzeResult.ts";
import Card from "./Card.tsx";
import ResultState from "./ResultState.tsx";
import SourceCard from "./SourceCard.tsx";

export default function ResultsDetails({ state, embedded = false }: { state: AnalysisState; embedded?: boolean }) {
    const result = "result" in state ? state.result : null;

    const Container = embedded ? "section" : "main";
    return (
        <Container className="clearvote-results">
            <header className="clearvote-results-header">
                <p className="clearvote-label">ClearVote</p>
                <h1>Analysis result</h1>
            </header>

            {result?.claim && (
                <section aria-labelledby="analyzed-claim">
                    <Card className="clearvote-result-content">
                        <h2 id="analyzed-claim">Analyzed claim</h2>
                        <p className="clearvote-claim-text">{result.claim}</p>
                    </Card>
                </section>
            )}

            <ResultState state={state} />

            {result && (
                <>
                    <section aria-labelledby="analysis-explanation">
                        <Card className="clearvote-result-content">
                            <h2 id="analysis-explanation">Explanation</h2>
                            <p>{result.explanation}</p>
                        </Card>
                    </section>
                    <section aria-labelledby="analysis-sources" className="clearvote-results-sources">
                        <h2 id="analysis-sources">Evidence sources</h2>
                        {result.sources.length > 0 ? (
                            <ul>
                                {result.sources.map((source, index) => (
                                    <li key={source.url + "#" + index}><SourceCard {...source} /></li>
                                ))}
                            </ul>
                        ) : (
                            <p className="clearvote-muted">No sources were returned for this analysis.</p>
                        )}
                    </section>
                </>
            )}
        </Container>
    );
}
