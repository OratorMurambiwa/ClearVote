import { Suspense } from "react";
import { createRoot } from "react-dom/client";

import { LoadingState } from "../components";
import { take_result } from "./ExtensionBridge.ts";
import ResultsScreen from "./ResultsScreen.tsx";
import "../styles/global.css";

const pending = take_result(window.location.hash);
if (window.location.hash) history.replaceState(null, "", window.location.pathname);

createRoot(document.getElementById("root")!).render(
    <Suspense fallback={<LoadingState message="Opening analysis result…" />}>
        <ResultsScreen pending={pending} />
    </Suspense>,
);
