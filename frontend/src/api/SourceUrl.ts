/** Validate a source URL before displaying or opening it. */
export function safe_source_url(value: string | null | undefined): string | undefined {
    if (!value || !/^https?:\/\//i.test(value.trim())) return undefined;

    try {
        const url = new URL(value);
        if (["http:", "https:"].includes(url.protocol) && !url.username && !url.password) {
            return url.href;
        }
    } catch {
        return undefined;
    }
    return undefined;
}
