import { extension_api } from "./ExtensionBridge.ts";

export function render_page_warning() {
    const old_notice = document.querySelector("[data-clearvote-warning]");
    if (old_notice) return;
    const host = document.createElement("div");
    host.setAttribute("data-clearvote-warning", "");
    const shadow = host.attachShadow({ mode: "closed" });
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(`
        :host {
            all: initial;
            position: fixed;
            z-index: 2147483647;
            inset: auto 16px 16px auto;
            max-width: min(340px, calc(100vw - 32px));
            color-scheme: light dark;
            font: 14px/1.4 system-ui, sans-serif;
        }
        section {
            display: flex;
            align-items: start;
            gap: 12px;
            padding: 14px;
            border: 1px solid light-dark(#d2d6dc, #343942);
            border-inline-start: 4px solid #6d4aff;
            border-radius: 12px;
            background: light-dark(#f8f9fb, #191c22);
            color: light-dark(#17191d, #f5f6f8);
            box-shadow: 0 6px 20px #0003;
        }
        p { margin: 3px 0 0; }
        button {
            color: inherit;
            background: transparent;
            border: 1px solid currentColor;
            border-radius: 6px;
            padding: 3px 7px;
            cursor: pointer;
            font: inherit;
        }
        button:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }
    `);
    shadow.adoptedStyleSheets = [sheet];
    const panel = document.createElement("section");
    const status = document.createElement("div");
    status.setAttribute("role", "status");
    const name = document.createElement("strong");
    name.textContent = "ClearVote";
    const message = document.createElement("p");
    message.textContent = "Evidence is available to review. Open ClearVote for the details.";
    status.append(name, message);
    const dismiss = document.createElement("button");
    dismiss.type = "button";
    dismiss.textContent = "Dismiss";
    dismiss.addEventListener("click", () => host.remove());
    panel.append(status, dismiss);
    panel.addEventListener("keydown", (event) => {
        if (event.key === "Escape") host.remove();
    });
    shadow.append(panel);
    document.documentElement.append(host);
}

export async function show_page_warning(target: { tabId: number; documentIds?: string[] }) {
    await extension_api().scripting.executeScript({ target, func: render_page_warning });
}
