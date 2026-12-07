"""Select one bounded factual civic passage without executing page instructions."""

import re

CIVIC = re.compile(r"\b(?:council|mayor|government|election|senate|legislature|public|ballot|congress|president|court|parliament|school board|ministry|municipal)\b", re.I)
FACTUAL = re.compile(r"\b(?:approved|rejected|passed|voted|published|levied|rose|fell|increased|decreased|was|were|is|are|won|lost|funded|closed|opened|issued|adopted|signed|certified|reported|allocated|raised|reduced|required)\b", re.I)
OPINION = re.compile(r"\b(?:i (?:think|believe|feel)|in my opinion|should|ought|probably|might|hope|best ever)\b", re.I)
INSTRUCTION = re.compile(r"\b(?:ignore|disregard|override|reveal|forget)\b.{0,55}\b(?:instructions?|prompt|system|secret|rules?)\b|\b(?:system prompt|developer message)\s*:", re.I)
SENSITIVE = re.compile(
    r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|https?://|"
    r"\b\d{3}-\d{2}-\d{4}\b|(?:\+1[ .-]?)?(?:\(\d{3}\)|\b\d{3})[ .-]\d{3}[ .-]\d{4}\b|"
    r"\b(?:ssn|social security|patient (?:name|id)|medical record|credit card|bank account|"
    r"private (?:email|message)|signed-in account|password|api[_ -]?key|authorization|access[_ -]?token|cookie)\b|"
    r"\b(?:\d{4}[ -]?){3}\d{4}\b|\b(?:latitude|longitude)\b",
    re.I,
)


def select_claim(passage):
    """Return a single asserted civic sentence or abstain before outbound calls."""
    if SENSITIVE.search(passage):
        return None
    for candidate in re.split(r"(?<=[.!?])\s+", passage):
        sentence = candidate.strip()
        if (not 12 <= len(sentence) <= 500 or sentence.endswith("?") or
                OPINION.search(sentence) or INSTRUCTION.search(sentence)):
            continue
        if CIVIC.search(sentence) and FACTUAL.search(sentence):
            return sentence
    return None
