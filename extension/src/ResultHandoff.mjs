const RESULT_LIFETIME_MS = 30_000;

/** Hold a bounded set of one-use results in the extension worker's memory. */
export function create_result_handoff({ now = Date.now, schedule = setTimeout } = {}) {
    const pending = new Map();

    return {
        create(result) {
            if (pending.size === 8) pending.delete(pending.keys().next().value);
            const id = crypto.randomUUID();
            pending.set(id, { result, expires_at: now() + RESULT_LIFETIME_MS });
            schedule(() => pending.delete(id), RESULT_LIFETIME_MS);
            return id;
        },
        take(id) {
            const entry = pending.get(id);
            pending.delete(id);
            return entry?.expires_at > now() ? entry.result : null;
        },
        discard(id) {
            pending.delete(id);
        },
    };
}

export function handle_result_message(runtime, handoff, message, sender) {
    if (sender.id !== runtime.id || !sender.url || !message) return undefined;
    const page = new URL(sender.url);
    if (page.href === runtime.getURL("src/popup.html")) {
        if (message.type === "clearvote:stash-result" && message.result) {
            return { id: handoff.create(message.result) };
        }
        if (message.type === "clearvote:discard-result") handoff.discard(message.id);
    }
    if (
        message.type === "clearvote:take-result"
        && /^[a-f0-9-]{36}$/i.test(message.id)
        && page.href.split("#")[0] === runtime.getURL("src/results.html")
        && (!page.hash || page.hash === "#" + message.id)
    ) {
        return { result: handoff.take(message.id) };
    }
    return undefined;
}

if (globalThis.chrome?.runtime?.onMessage) {
    const runtime = chrome.runtime;
    const handoff = create_result_handoff();
    runtime.onMessage.addListener((message, sender, send_response) => {
        const response = handle_result_message(runtime, handoff, message, sender);
        if (response !== undefined) send_response(response);
    });
}
