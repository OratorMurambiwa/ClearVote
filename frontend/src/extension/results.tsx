import { Suspense } from "react";
import { createRoot } from "react-dom/client";

import ResultsDetails from "../components/ResultsDetails.tsx";
import { take_result } from "./ExtensionBridge.ts";
import ResultsScreen from "./ResultsScreen.tsx";
import "../styles/global.css";
import "./results.css";

const pending = take_result(window.location.hash);
if (window.location.hash) history.replaceState(null, "", window.location.pathname);

createRoot(document.getElementById("root")!).render(
    <Suspense fallback={<ResultsDetails state={{ kind: "loading" }} />}>
        <ResultsScreen pending={pending} />
    </Suspense>,
);
