# ClearVote privacy disclosure draft

Draft for the fellowship team. Fill in the operator, contact address,
actual host, and enabled recipients before public distribution.

## What Analyze sends

When you select **Analyze**, the extension identifies a short visible
passage on the current page and sends it to the ClearVote backend. The
local extractor caps output at 1,000 characters. The website submits only
what you paste into the analysis form. Use public articles and leave out
private messages, account information, credentials, and personal data.

The backend screens for common sensitive patterns and selects one
short civic claim for provider lookup. It can send that claim to Google
Fact Check Tools. If a deployment explicitly enables Tavily, the optional
fallback can also receive that claim. Provider terms and their retention
practices apply to those requests. Google requires the claim in the upstream HTTPS query URL. The application does not log that URL. Optional BART ranking is local to the
server and does not call a hosted model.

The extension avoids form controls, hidden elements, and known private
page patterns. Those checks are heuristic. A private page or a sensitive
passage may evade pattern matching. Avoid running ClearVote on pages
containing private or personal material.

## Data retention and controls

The extension has no persistent result store or browsing history store.
Learn More keeps a bounded result in extension worker memory for up to
30 seconds and consumes the transfer token on first use. The results
tab may display the analysis in memory while open. The URLs contain no
submitted passage. The backend does not write submitted passages or
provider payloads to a database or application log, and does not infer
or maintain political-affiliation profiles.

Production startup disables access logs. The application logs only
analysis status and elapsed time, with health checks for availability.
Before a public pilot, configure application log retention at **seven
days or less**, remove older exports, disable unnecessary edge logs where
possible, and verify what the host retains. Do not ship logs to an
external sink without matching retention and deletion controls. Delete
any troubleshooting export after diagnosis and within seven days.
These are proposed operator rules. Host and provider settings are still
unverified.

Opening an original source navigates to that publisher. The publisher's
own privacy practices apply. The extension opens those links without
a referrer. The displayed review rating is the original publisher’s
assessment and the tool can return uncertainty.

## Before publishing this draft

- Provide the responsible operator and a channel to report privacy or evidence errors.
- Confirm current hosting and provider terms, retention, region, and disclosure.
- Validate the Chrome distribution privacy listing and user-consent requirements.
- Publish the policy and test it against actual network and logging behavior.
