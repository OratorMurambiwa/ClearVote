import { FEEDBACK } from "./SiteContent.ts";

export default function Privacy() {
    return (
        <main id="site-main" tabIndex={-1} className="site-shell site-section site-privacy">
            <p className="site-kicker">Draft · Pending review</p>
            <h1>ClearVote Privacy Policy</h1>
            <p>This draft describes the current implementation. Hosting and provider retention settings still need review before public release.</p>
            <h2>What ClearVote processes</h2>
            <p>This website includes an illustrative demo that uses static examples. The Chrome extension can read a bounded selection or a short visible passage from the current tab. It uses Chrome’s activeTab and scripting permissions and requests network access to the configured API host.</p>
            <h2>When information is sent</h2>
            <p>The extension sends a passage to the backend when you choose Analyze. The backend selects a short claim for third-party evidence lookup where configured. Google Fact Check is the primary lookup option. Optional live search uses Tavily if enabled. These services can apply their own logging and retention policies.</p>
            <h2>Storage and retention</h2>
            <p>ClearVote does not maintain a browsing history or political profile. The extension temporarily holds a result in memory for Learn More, then clears it when consumed or expired. The link carries a temporary identifier. The website can remember your theme on this device.</p>
            <p>The production application is designed to log request status and timing. The proposal is to retain application logs for at most seven days and remove troubleshooting exports after diagnosis. Actual host and provider settings must be verified before release.</p>
            <h2>Current limitations</h2>
            <p>Page and text filters can miss sensitive content. Analyze public material and avoid private messages, personal details, medical or financial information, and credentials. Opening an original source takes you to that publisher’s website, where its policies apply.</p>
            <h2>Feedback</h2>
            <p><a href={FEEDBACK}>Contact ClearVote through GitHub Issues</a>. Reports are public, so omit private passages and personal information.</p>
        </main>
    );
}
