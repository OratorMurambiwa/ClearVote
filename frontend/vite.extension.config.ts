import { copyFileSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const root = fileURLToPath(new URL("../extension/", import.meta.url));
const out_dir = resolve(root, "dist");
const endpoint = new URL(process.env.CLEARVOTE_EXTENSION_API_URL || "http://127.0.0.1:8000/analyze");
const local = ["localhost", "127.0.0.1", "[::1]"].includes(endpoint.hostname);
if (
    (endpoint.protocol !== "https:" && !(local && endpoint.protocol === "http:"))
    || endpoint.username || endpoint.password || endpoint.hash || endpoint.search
    || endpoint.pathname !== "/analyze"
) throw new Error("Configure an HTTPS /analyze URL or an HTTP loopback /analyze URL.");

export default defineConfig({
    root,
    base: "./",
    publicDir: false,
    plugins: [
        react(),
        {
            name: "clearvote-extension",
            writeBundle() {
                const manifest = JSON.parse(readFileSync(resolve(root, "manifest.json"), "utf8"));
                manifest.host_permissions = [endpoint.protocol + "//" + endpoint.hostname + "/*"];
                writeFileSync(resolve(out_dir, "manifest.json"), JSON.stringify(manifest, null, 2));
                for (const file of ["VisibleTextExtractor.js", "ResultHandoff.mjs"]) {
                    copyFileSync(resolve(root, "src", file), resolve(out_dir, "src", file));
                }
            },
        },
    ],
    define: { __CLEARVOTE_API_URL__: JSON.stringify(endpoint.href) },
    build: {
        outDir: out_dir,
        emptyOutDir: true,
        rolldownOptions: {
            input: {
                popup: resolve(root, "src/popup.html"),
                results: resolve(root, "src/results.html"),
            },
        },
    },
});
