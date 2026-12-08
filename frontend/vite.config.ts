import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { resolve_build_environment } from "./BuildEnvironment.ts";

const root = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig(({ mode }) => {
    const vars = loadEnv(mode, root, "CLEARVOTE_API_URL");
    const configuration = resolve_build_environment(mode, vars.CLEARVOTE_API_URL);
    return {
        plugins: [react()],
        envPrefix: [],
        define: {
            __CLEARVOTE_API_URL__: JSON.stringify(configuration.endpoint),
            __CLEARVOTE_ALLOW_MOCK__: JSON.stringify(configuration.allow_mock),
        },
    };
});
