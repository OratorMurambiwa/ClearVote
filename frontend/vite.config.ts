import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { resolve_build_environment } from "./BuildEnvironment.ts";
import { chrome_listing } from "./src/landing/Release.ts";

const root = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig(({ mode }) => {
    const vars = loadEnv(mode, root, "CLEARVOTE_");
    const local_analysis = mode === "development" || mode === "testing";
    const configuration = local_analysis ? resolve_build_environment(mode, vars.CLEARVOTE_API_URL) : null;
    return {
        plugins: [react()],
        envPrefix: [],
        build: {
            rollupOptions: {
                input: {
                    home: fileURLToPath(new URL("./index.html", import.meta.url)),
                    privacy: fileURLToPath(new URL("./privacy/index.html", import.meta.url)),
                },
            },
        },
        define: {
            __CLEARVOTE_API_URL__: JSON.stringify(configuration?.endpoint ?? ""),
            __CLEARVOTE_ALLOW_MOCK__: JSON.stringify(configuration?.allow_mock ?? false),
            __CLEARVOTE_CHROME_LISTING__: JSON.stringify(chrome_listing(
                vars.CLEARVOTE_PUBLIC_RELEASE, vars.CLEARVOTE_CHROME_WEB_STORE_URL,
            )),
        },
    };
});
