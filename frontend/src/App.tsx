import { lazy, Suspense } from "react";
import Site from "./landing/Site.tsx";

const LocalAnalysis = import.meta.env.MODE === "development" || import.meta.env.MODE === "testing"
    ? lazy(() => import("./LocalAnalysis.tsx")) : null;

export default function App() {
    if (LocalAnalysis && window.location.pathname.replace(/\/$/, "") === "/analysis") {
        return <Suspense fallback={<main role="status">Loading analysis…</main>}><LocalAnalysis /></Suspense>;
    }
    return <Site privacy={window.location.pathname.replace(/\/$/, "") === "/privacy"} />;
}
