import { copyFileSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { resolve_build_environment } from "./BuildEnvironment.ts";

const root = fileURLToPath(new URL("../extension/", import.meta.url));
const out_dir = resolve(root, "dist");
const env_dir = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig(({ mode }) => {
    const vars = loadEnv(mode, env_dir, ["CLEARVOTE_API_URL", "CLEARVOTE_EXTENSION_API_URL"]);
    const configuration = resolve_build_environment(mode, vars.CLEARVOTE_API_URL || vars.CLEARVOTE_EXTENSION_API_URL);
    return {
        envPrefix: [],
        root,
        base: "./",
        publicDir: false,
        plugins: [
            react(),
            {
                name: "clearvote-extension",
                writeBundle() {
                    const manifest = JSON.parse(readFileSync(resolve(root, "manifest.json"), "utf8"));
                    manifest.host_permissions = [configuration.host_permission];
                    writeFileSync(resolve(out_dir, "manifest.json"), JSON.stringify(manifest, null, 2));
                    for (const file of ["VisibleTextExtractor.js", "ResultHandoff.mjs"]) {
                        copyFileSync(resolve(root, "src", file), resolve(out_dir, "src", file));
                    }
                },
            },
        ],
        define: {
            __CLEARVOTE_API_URL__: JSON.stringify(configuration.endpoint),
            __CLEARVOTE_ALLOW_MOCK__: JSON.stringify(configuration.allow_mock),
        },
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
    };
});
