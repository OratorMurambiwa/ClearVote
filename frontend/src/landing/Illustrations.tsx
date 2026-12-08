import Card from "../components/Card.tsx";
import StatusBadge from "../components/StatusBadge.tsx";

const symbols: Record<string, string> = {
    search: "\u2315", check: "\u2713", link: "\u2197", text: "\u2261", help: "?", shield: "\u25c7",
    chrome: "\u25ce", sun: "\u2600", moon: "\u263e", menu: "\u2630", arrow: "\u2192",
};

export function Icon({ name }: { name: string }) {
    return <span className="site-icon" aria-hidden="true">{symbols[name]}</span>;
}

export function Brand() {
    return <a href="/" className="site-brand"><span aria-hidden="true">✓</span>ClearVote</a>;
}

export function BrowserPreview() {
    return (
        <figure className="site-browser">
            <div className="site-browser-bar">
                <span className="site-dots" aria-hidden="true"><i /><i /><i /></span>
                <span className="site-address">civic-journal.example</span>
            </div>
            <div className="site-browser-content">
                <article className="site-article">
                    <small>LOCAL NEWS</small>
                    <h2>A new chapter for the library</h2>
                    <div className="site-article-image" aria-hidden="true">
                        <span /><span /><span /><span /><span /><span /><span />
                    </div>
                    <p><mark>The town council approved funding for the library expansion.</mark></p>
                    <div className="site-article-lines" aria-hidden="true" />
                </article>
                <Card className="site-popup-example">
                    <strong><span aria-hidden="true">✓</span> ClearVote</strong>
                    <StatusBadge label="Relevant fact check" status="success" />
                    <p>A publisher reviewed the same claim.</p>
                    <span className="site-preview-link">Learn More <Icon name="arrow" /></span>
                </Card>
            </div>
            <figcaption>Illustrative demonstration · fictional claim and result</figcaption>
        </figure>
    );
}
