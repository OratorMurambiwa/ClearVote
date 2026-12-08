export const REPOSITORY = "https://github.com/OratorMurambiwa/ClearVote";
export const FEEDBACK = REPOSITORY + "/issues";

export const features = [
    ["search", "Evidence-based analysis", "Explore relevant evidence behind a selected factual claim."],
    ["check", "Relevant fact checks", "See when a publisher has reviewed the same claim or a related one."],
    ["link", "Original source attribution", "Follow the original link and check the publisher, date, and context."],
    ["text", "Transparent explanations", "See why the available evidence led to the result you received."],
    ["help", "Clear uncertainty", "Know when evidence is limited, conflicting, or temporarily unavailable."],
    ["shield", "Privacy-conscious browsing", "Analysis starts when you ask. ClearVote uses a short passage from the active tab."],
] as const;

export const questions = [
    ["What is ClearVote?", "ClearVote is a Chrome extension that helps you explore evidence behind online civic claims."],
    ["How does ClearVote work?", "Choose Analyze on a public page. ClearVote sends a short passage for analysis and looks for relevant fact checks. Learn More shows the assessment and available sources."],
    ["Is ClearVote free?", "You can explore this website and its demonstration for free. Public extension availability and any future pricing have yet to be announced."],
    ["Is ClearVote politically neutral?", "ClearVote is designed to be nonpartisan. It attributes findings to sources so you can inspect their reasoning and reach your own conclusions."],
    ["How accurate is ClearVote?", "Results depend on claim selection, source coverage, and context. Check the original sources before relying on a result. Independent evaluation is ongoing."],
    ["What happens when there is not enough evidence?", "ClearVote reports that the claim could not be assessed with the available evidence. A missing fact check does not establish whether a claim is true or false."],
    ["Does ClearVote collect my browsing history?", "The extension does not keep a browsing history. When you request analysis, a short passage may be sent to the backend. See the draft privacy policy for details."],
    ["Which browsers are supported?", "The extension is designed for Google Chrome. Other browsers are not currently supported."],
    ["How do I install ClearVote?", "When a public listing is approved, Add to Chrome will open it in the Chrome Web Store. Until then, you can try the demonstration on this site."],
    ["How can I report an incorrect result?", "Report the issue on GitHub. Share the public source and the behavior you expected. Leave out private passages and personal information."],
] as const;
