const LOCAL_API = "http://127.0.0.1:8000/analyze";
const LOOPBACK = new Set(["localhost", "127.0.0.1", "[::1]"]);

export function resolve_build_environment(mode: string, configured?: string) {
    if (!["development", "testing", "production"].includes(mode)) {
        throw new Error("Use ClearVote mode development, testing, or production.");
    }
    const production = mode === "production";
    if (production && !configured?.trim()) {
        throw new Error("Set CLEARVOTE_API_URL to the deployed HTTPS /analyze URL.");
    }
    let endpoint: URL;
    try {
        endpoint = new URL(configured?.trim() || LOCAL_API);
    } catch {
        throw new Error("CLEARVOTE_API_URL must be an absolute /analyze URL.");
    }
    const loopback = LOOPBACK.has(endpoint.hostname);
    if (
        (production && (loopback || endpoint.protocol !== "https:"))
        || (!production && endpoint.protocol !== "https:" && !(loopback && endpoint.protocol === "http:"))
        || endpoint.username || endpoint.password
        || endpoint.href.includes("?") || endpoint.href.includes("#")
        || endpoint.pathname !== "/analyze" || endpoint.hostname.includes("*")
    ) throw new Error("Use an HTTPS /analyze URL without credentials, query, or fragment. HTTP is local only.");

    return { endpoint: endpoint.href,
        host_permission: endpoint.protocol + "//" + endpoint.hostname + "/*",
        allow_mock: !production,
    };
}
