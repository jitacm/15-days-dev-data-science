"""Text analysis for ComplaintLens."""

import re
from collections import Counter
from wordcloud import STOPWORDS

STOP = set(STOPWORDS) | set(
    "would could also get got said one redacted xxx xxxx cfpb".split()
)


def tokens(value):
    """Ignore redactions, numbers, short words and stop words."""
    if not isinstance(value, str):
        return []
    return [
        t
        for t in re.findall(r"\b[a-z]{3,}\b", value.lower())
        if t not in STOP and "xx" not in t
    ]


def frequencies(d):
    return Counter(
        t for s in d["Consumer complaint narrative"].dropna() for t in tokens(s)
    )
