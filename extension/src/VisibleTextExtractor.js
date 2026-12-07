{
    /** Selects a short, visible passage only when a user requests analysis. */
    class VisibleTextExtractor {
        static MAX_TEXT_LENGTH = 1000;
        static EXCLUDED = [
            "form", "input", "textarea", "select", "button", "script", "style", "noscript",
            "nav", "footer", "aside", "[hidden]", "[aria-hidden='true']", "[inert]",
            "[contenteditable]:not([contenteditable='false'])", "[role='dialog']",
            "[role='textbox']", "[data-clearvote-warning]",
        ].join(",");

        static is_visible(element) {
            for (let node = element; node; node = node.parentElement) {
                const style = window.getComputedStyle(node);
                if (style.display === "none" || style.visibility !== "visible" || style.opacity === "0") {
                    return false;
                }
            }
            return true;
        }

        static extract_visible_text() {
            const page = new URL(location.href);
            let path;
            try {
                path = decodeURIComponent(page.pathname);
            } catch {
                return "";
            }
            const private_labels = /^(?:mail|webmail|inbox|chat|messages?|account|login|banking|mychart|patient)$/i;
            const private_path = /(?:^|[\/._-])(?:inbox|messages?|mail|account|login|signin|sign-in|private|banking|checkout|patient|mychart|portal)(?:$|[\/._-])/i;
            if (
                !["http:", "https:"].includes(page.protocol)
                || page.hostname.split(".").some((label) => private_labels.test(label))
                || private_path.test(path)
                || [...page.searchParams.keys()].some((key) => /^(?:token|session|password|api[_-]?key|access[_-]?token)$/i.test(key))
                || document.querySelector("input[type='password']")
            ) return "";

            const blocks = document.querySelectorAll("article p, article blockquote, main p, main blockquote");
            for (const block of blocks) {
                if (block.closest(VisibleTextExtractor.EXCLUDED) || !VisibleTextExtractor.is_visible(block)) continue;
                const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
                let passage = "";
                for (let node = walker.nextNode(); node; node = walker.nextNode()) {
                    const parent = node.parentElement;
                    if (!parent || parent.closest(VisibleTextExtractor.EXCLUDED)) continue;
                    if (!VisibleTextExtractor.is_visible(parent)) continue;
                    passage += node.textContent;
                    if (passage.length >= VisibleTextExtractor.MAX_TEXT_LENGTH) break;
                }
                const clean = passage.replace(/\s+/g, " ").trim();
                if (clean) return Array.from(clean).slice(0, VisibleTextExtractor.MAX_TEXT_LENGTH).join("");
            }
            return "";
        }
    }

    globalThis.VisibleTextExtractor = VisibleTextExtractor;
}
