/** Resolve the approved store listing without accepting arbitrary redirects. */
export function chrome_listing(enabled?: string, listing?: string) {
    if (enabled !== "1" || !listing) return null;
    const match = /^https:\/\/chromewebstore\.google\.com\/detail\/(?:[a-z0-9-]+\/)?([a-p]{32})\/?$/.exec(listing.trim());
    return match ? "https://chromewebstore.google.com/detail/" + match[1] : null;
}
