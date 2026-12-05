"""Request schema for the analysis endpoint."""

from pydantic import BaseModel, StrictStr


class AnalyzeRequest(BaseModel):
    """The bounded passage submitted for analysis."""

    text: StrictStr
