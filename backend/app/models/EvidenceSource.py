"""Evidence-link schema for analysis results."""

from pydantic import BaseModel, HttpUrl


class EvidenceSource(BaseModel):
    """A source and optional metadata supplied by the evidence provider."""

    url: HttpUrl
    title: str | None = None
    publisher: str | None = None
    published_date: str | None = None
    snippet: str | None = None
