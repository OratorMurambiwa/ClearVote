import { parse_result } from "../api/AnalyzeResult.ts";
import type { AnalysisState, AnalyzeResult } from "../api/AnalyzeResult.ts";

interface DocumentTarget {
    tabId: number;
    documentIds?: string[];
}

interface ChromeExtension {
    tabs: {
        query(query: { active: boolean; currentWindow: boolean }): Promise<{ id?: number }[]>;
        create(options: { url: string }): Promise<unknown>;
    };
    scripting: {
        executeScript<T = void>(options: {
            target: DocumentTarget;
            files?: string[];
            func?: () => T;
        }): Promise<{ result?: T; documentId: string }[]>;
    };
    runtime: {
        getURL(path: string): string;
        sendMessage(message: unknown): Promise<unknown>;
    };
}

export function extension_api(): ChromeExtension {
    return (globalThis as typeof globalThis & { chrome: ChromeExtension }).chrome;
}

function extract_passage() {
    const isolated = globalThis as typeof globalThis & {
        VisibleTextExtractor?: { extract_visible_text(): string };
    };
    return isolated.VisibleTextExtractor?.extract_visible_text() ?? "";
}

export async function capture_passage(chrome = extension_api()) {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab?.id === undefined) throw new Error("No active webpage.");
    const target = { tabId: tab.id };
    const [injected] = await chrome.scripting.executeScript({
        target, files: ["src/VisibleTextExtractor.js"],
    });
    if (!injected?.documentId) throw new Error("No readable webpage.");
    const document_target = { ...target, documentIds: [injected.documentId] };
    const [capture] = await chrome.scripting.executeScript({
        target: document_target, func: extract_passage,
    });
    return { target: document_target, text: capture?.result ?? "" };
}

export async function open_result(result: AnalyzeResult, chrome = extension_api()) {
    const response = await chrome.runtime.sendMessage({ type: "clearvote:stash-result", result });
    const id = (response as { id?: string } | undefined)?.id;
    if (!id || !/^[a-f0-9-]{36}$/i.test(id)) throw new Error("Could not prepare the results page.");
    try {
        await chrome.tabs.create({ url: chrome.runtime.getURL("src/results.html") + "#" + id });
    } catch (error) {
        await chrome.runtime.sendMessage({ type: "clearvote:discard-result", id }).catch(() => {});
        throw error;
    }
}

export async function take_result(hash: string, chrome = extension_api()): Promise<AnalysisState> {
    const unavailable = {
        kind: "error",
        message: "This result is unavailable or expired. Open ClearVote on the original page and analyze again.",
    } as const;
    const id = hash.slice(1);
    if (!/^[a-f0-9-]{36}$/i.test(id)) return unavailable;
    try {
        const response = await chrome.runtime.sendMessage({ type: "clearvote:take-result", id });
        const result = (response as { result?: unknown } | undefined)?.result;
        return result ? parse_result(result) : unavailable;
    } catch {
        return unavailable;
    }
}
