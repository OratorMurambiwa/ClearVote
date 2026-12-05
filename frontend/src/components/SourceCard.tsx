import { safe_source_url } from "../api/SourceUrl.ts";
import Card from "./Card.tsx";
import StatusBadge from "./StatusBadge.tsx";

interface SourceCardProps {
    title?: string | null;
    publisher?: string | null;
    snippet?: string | null;
    summary?: string | null;
    url?: string | null;
    published_date?: string | null;
    status?: string;
    tone?: "warning" | "success" | "error" | "neutral";
}

export default function SourceCard({
    title,
    publisher,
    snippet,
    summary,
    url,
    published_date,
    status,
    tone,
}: SourceCardProps) {
    const source_url = safe_source_url(url);
    const publication = published_date?.trim();
    const date = publication?.match(/^\d{4}-\d{2}-\d{2}(?=$|T)/)?.[0];
    const evidence = snippet?.trim() || summary?.trim();

    return (
        <article>
            <Card className="clearvote-source-card">
                <h3 className="clearvote-source-title">{title?.trim() || "Evidence source"}</h3>
                <p className="clearvote-source-meta">
                    {publisher?.trim() || "Publisher unavailable"}
                    {publication && (
                        <> · {date ? <time dateTime={date}>{date}</time> : publication}</>
                    )}
                </p>
                {status && <StatusBadge label={status} status={tone} />}
                {evidence && <p className="clearvote-source-summary">{evidence}</p>}
                {source_url && (
                    <a
                        className="clearvote-source-link"
                        href={source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        Open original source
                    </a>
                )}
            </Card>
        </article>
    );
}
