import { useState } from "react";
import Card from "../components/Card.tsx";
import SourceCard from "../components/SourceCard.tsx";
import StatusBadge from "../components/StatusBadge.tsx";

const examples = [
    {
        label: "Relevant fact check found", tone: "success",
        assessment: "A publisher reviewed the same claim.",
        explanation: "The review addresses the same council decision and funding proposal.",
        sources: [{ title: "Library funding vote reviewed", publisher: "Example Civic Desk", snippet: "The review describes the vote on the library expansion." }],
    },
    {
        label: "Related evidence found", tone: "neutral",
        assessment: "A related report provides context.",
        explanation: "The report covers an earlier proposal. It does not establish whether the later vote took place.",
        sources: [{ title: "The library proposal explained", publisher: "Example Civic Desk", snippet: "The proposal was scheduled for discussion before the vote." }],
    },
    {
        label: "Conflicting evidence", tone: "warning",
        assessment: "The example sources disagree about the decision.",
        explanation: "Check whether the two reports describe the same meeting and version of the budget.",
        sources: [
            { title: "Funding listed as approved", publisher: "Example Civic Desk", snippet: "The report describes the proposed budget as adopted." },
            { title: "Decision listed as deferred", publisher: "Example Town Bulletin", snippet: "The bulletin describes a later meeting with no final vote." },
        ],
    },
    {
        label: "Not enough evidence", tone: "neutral",
        assessment: "There is not enough evidence to assess the claim.",
        explanation: "The available sources do not establish what the council voted on.", sources: [],
    },
    {
        label: "Verification unavailable", tone: "error",
        assessment: "The evidence service is unavailable.",
        explanation: "The claim remains unassessed. In the extension, you can try again later.", sources: [],
    },
] as const;

export default function ProductDemo() {
    const [selected, set_selected] = useState(0);
    const example = examples[selected];

    return (
        <section className="site-section site-demo" id="results" aria-labelledby="demo-heading">
            <div className="site-shell">
                <div className="site-heading">
                    <p className="site-kicker">Product demonstration</p>
                    <h2 id="demo-heading">See what a result looks like.</h2>
                    <p>Explore fictional examples. The demo makes no live searches.</p>
                </div>
                <div className="site-demo-grid">
                    <fieldset>
                        <legend>Choose a result</legend>
                        {examples.map(({ label }, index) => (
                            <label key={label}>
                                <input type="radio" name="example" checked={index === selected}
                                    onChange={() => set_selected(index)} />
                                <span>{label}</span>
                            </label>
                        ))}
                    </fieldset>
                    <Card className="site-demo-result">
                        <p className="site-kicker">Example claim</p>
                        <h3>The town council approved funding for the library expansion.</h3>
                        <div role="status">
                            <StatusBadge label={example.label} status={example.tone} />
                            <p><strong>{example.assessment}</strong></p>
                            <p>{example.explanation}</p>
                            {example.sources.map((source) => <SourceCard key={source.title} {...source} status="Fictional source" />)}
                            {example.sources.length === 0 && <p>No example sources are shown for this result.</p>}
                        </div>
                    </Card>
                </div>
            </div>
        </section>
    );
}
