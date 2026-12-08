import { useEffect, useRef, useState } from "react";
import { Brand, BrowserPreview, Icon } from "./Illustrations.tsx";
import Privacy from "./Privacy.tsx";
import ProductDemo from "./ProductDemo.tsx";
import { features, questions, FEEDBACK, REPOSITORY } from "./SiteContent.ts";
import "./site.css";

declare const __CLEARVOTE_CHROME_LISTING__: string | null;

const COPYRIGHT_YEAR = new Date().getFullYear();
const links = [["features", "Features"], ["how", "How It Works"], ["about", "About"], ["faq", "FAQ"]] as const;
const steps = [
    ["search", "Select", "Choose a claim you want to explore."],
    ["check", "Analyze", "Discover relevant fact checks and evidence."],
    ["link", "Understand", "Explore the sources, consider the context, and draw your own conclusions."],
] as const;

function Install() {
    const listing = __CLEARVOTE_CHROME_LISTING__;
    return listing ? <a className="site-button site-primary" href={listing}><Icon name="chrome" />Add to Chrome</a>
        : <button type="button" className="site-button site-primary site-unpublished" disabled><Icon name="chrome" />Add to Chrome</button>;
}

function Header() {
    const [menu, set_menu] = useState(false);
    const [dark, set_dark] = useState(() => {
        const saved = localStorage.getItem("clearvote-site-theme");
        return saved ? saved === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    });
    const toggle = useRef<HTMLButtonElement>(null);
    useEffect(() => {
        document.documentElement.dataset.theme = dark ? "dark" : "light";
    }, [dark]);
    return (
        <header className="site-header" onKeyDown={(event) => {
            if (event.key === "Escape" && menu) { set_menu(false); toggle.current?.focus(); }
        }}>
            <div className="site-shell site-header-inner">
                <Brand />
                <button ref={toggle} type="button" className="site-menu-button" aria-expanded={menu}
                    aria-controls="site-nav" aria-label={menu ? "Close navigation" : "Open navigation"}
                    onClick={() => set_menu(!menu)}><Icon name="menu" /></button>
                <nav id="site-nav" className={menu ? "site-nav open" : "site-nav"} aria-label="Main">
                    {links.map(([id, label]) => <a key={id} href={"/#" + id} onClick={() => set_menu(false)}>{label}</a>)}
                </nav>
                <div className="site-tools">
                    <button type="button" className="site-theme" aria-label="Dark mode" aria-pressed={dark} onClick={() => {
                        localStorage.setItem("clearvote-site-theme", dark ? "light" : "dark");
                        set_dark(!dark);
                    }}><Icon name={dark ? "sun" : "moon"} /></button>
                    <Install />
                </div>
            </div>
        </header>
    );
}

function Landing() {
    return (
        <main id="site-main" tabIndex={-1}>
            <section className="site-hero site-shell">
                <div className="site-hero-copy">
                    <p className="site-kicker"><span /> Evidence for everyday browsing</p>
                    <h1>Think critically.<br /><em>Verify confidently.</em></h1>
                    <p className="site-lead">Explore the evidence behind online claims, discover reliable sources, and make informed decisions with ClearVote.</p>
                    <div className="site-actions"><Install /><a className="site-button site-secondary" href="#how">See how it works <Icon name="arrow" /></a></div>
                    {!__CLEARVOTE_CHROME_LISTING__ && <p className="site-install-note">Coming soon to the Chrome Web Store</p>}
                </div>
                <BrowserPreview />
            </section>
            <ul className="site-trust site-shell">
                <li><Icon name="shield" />Privacy-conscious</li>
                <li><Icon name="check" />Nonpartisan</li>
                <li><Icon name="search" />Evidence-based</li>
            </ul>
            <section className="site-shell site-section" id="how">
                <div className="site-heading"><p className="site-kicker">How it works</p><h2>From information to understanding.</h2></div>
                <ol className="site-grid site-steps">{steps.map(([icon, title, description]) => (
                    <li key={title}><Icon name={icon} /><h3>{title}</h3><p>{description}</p></li>
                ))}</ol>
            </section>
            <section className="site-section site-feature-band" id="features">
                <div className="site-shell">
                    <div className="site-heading"><p className="site-kicker">Features</p><h2>Go beyond the headline.</h2></div>
                    <ul className="site-grid site-features">{features.map(([icon, title, description]) => (
                        <li key={title}><Icon name={icon} /><h3>{title}</h3><p>{description}</p></li>
                    ))}</ul>
                </div>
            </section>
            <ProductDemo />
            <section className="site-section site-mission" id="about">
                <div className="site-shell">
                    <p className="site-kicker">Our mission</p>
                    <h2>Better information. Better decisions.</h2>
                    <p>We believe everyone deserves access to reliable information, the knowledge to make informed decisions, the openness to question their own beliefs, and the empathy to consider how their decisions affect others.</p>
                    <p>ClearVote helps you explore evidence without telling you what to believe.</p>
                </div>
            </section>
            <section className="site-shell site-section site-faq" id="faq">
                <div className="site-heading"><p className="site-kicker">FAQ</p><h2>Questions about ClearVote</h2></div>
                {questions.map(([question, answer], index) => (
                    <details key={question}><summary>{question}</summary><p>{answer}
                        {index === 6 && <> <a href="/privacy/">Read the privacy draft.</a></>}
                        {index === 9 && <> <a href={FEEDBACK}>Open GitHub Issues.</a></>}
                    </p></details>
                ))}
            </section>
            <section className="site-section site-final">
                <div className="site-shell"><h2>A more informed world starts with curiosity.</h2>
                    <p>Make critical thinking part of your everyday browsing.</p><Install />
                    {!__CLEARVOTE_CHROME_LISTING__ && <p className="site-install-note">Coming soon to the Chrome Web Store</p>}
                </div>
            </section>
        </main>
    );
}

export default function Site({ privacy }: { privacy: boolean }) {
    return <div className="clearvote-site">
        <a className="site-skip" href="#site-main">Skip to content</a>
        <Header />
        {privacy ? <Privacy /> : <Landing />}
        <footer className="site-shell site-footer">
            <div><Brand /><small>© {COPYRIGHT_YEAR} ClearVote</small></div>
            <nav aria-label="Footer">
                <a href="/#about">About</a><a href="/#features">Features</a><a href="/#faq">FAQ</a>
                <a href="/privacy/">Privacy Policy</a><a href={FEEDBACK}>Contact</a>
                <a href={FEEDBACK}>Report an Issue</a><a href={REPOSITORY}>GitHub repository</a>
            </nav>
        </footer>
    </div>;
}
