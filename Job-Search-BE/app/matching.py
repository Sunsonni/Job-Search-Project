"""Pure functions that find keywords in resume text and score jobs against them."""

import re

from app.generic_terms import extract_generic_terms
from app.skills import SKILLS, TITLES

MAX_KEYWORDS = 20

# At most this many of the keywords may come from the generic extractor, so a tech
# resume that also repeats a few ordinary words is not flooded with them.
MAX_GENERIC_KEYWORDS = 10

# Short or common-word skills that only count when written with a capital letter
# ("Go", "R", "Excel"), so "go to market" and "excel at" don't produce false matches.
CAPITALIZED_ONLY = {"c", "r", "go", "excel", "spark", "swift", "rest"}


def build_pattern(name: str, capitalized_only: bool = False) -> re.Pattern:
    """Build a regex that finds `name` as a whole term in text.

    A plain \\b word boundary breaks on names like "c++" or ".net", so we spell out
    what may not touch the term instead:
      - before it: a letter, digit, "_" or "." (so "js" is not found inside "Vue.js")
      - after it: a letter, digit, "_", "+" or "#" (so "c" is not found inside "C++"),
        or a "." followed by a letter (so "vue" is not also counted inside "Vue.js")
    """
    not_before = r"(?<![\w.])"
    not_after = r"(?![\w+#]|\.\w)"

    if capitalized_only:
        return re.compile(not_before + re.escape(name.capitalize()) + not_after)
    return re.compile(not_before + re.escape(name) + not_after, re.IGNORECASE)


def count_mentions(text: str, vocabulary: dict[str, list[str]]) -> list[tuple[str, int]]:
    """Count how often each term (or any of its aliases) appears in the text.

    Returns (term, mentions) pairs for the terms that appear, most mentioned first.
    """
    found = []

    for term, aliases in vocabulary.items():
        main_pattern = build_pattern(term, capitalized_only=term in CAPITALIZED_ONLY)
        mentions = len(main_pattern.findall(text))

        for alias in aliases:
            mentions += len(build_pattern(alias).findall(text))

        if mentions > 0:
            found.append((term, mentions))

    # Python's sort is stable, so terms with equal counts keep their list order.
    return sorted(found, key=lambda pair: pair[1], reverse=True)


def known_terms() -> set[str]:
    """Every curated term and alias, lowercase, so the generic extractor can skip them."""
    vocabulary = {**SKILLS, **TITLES}
    return {name.lower() for term, aliases in vocabulary.items() for name in [term, *aliases]}


def extract_keywords(text: str) -> list[dict]:
    """Suggest keywords found in resume text.

    Returns a list like [{"term": "python", "kind": "skill", "count": 3}, ...], capped
    at MAX_KEYWORDS, in this order:
      1. job titles and 2. skills from the curated lists in skills.py (tech-focused),
      3. "term" entries: repeated words and phrases from the resume itself, which fill
         the remaining slots and cover fields the curated lists don't know.
    """
    keywords = []

    for term, count in count_mentions(text, TITLES):
        keywords.append({"term": term, "kind": "title", "count": count})

    for term, count in count_mentions(text, SKILLS):
        keywords.append({"term": term, "kind": "skill", "count": count})

    keywords = keywords[:MAX_KEYWORDS]

    generic_limit = min(MAX_KEYWORDS - len(keywords), MAX_GENERIC_KEYWORDS)
    if generic_limit > 0:
        for term, count in extract_generic_terms(text, skip=known_terms(), limit=generic_limit):
            keywords.append({"term": term, "kind": "term", "count": count})

    return keywords


def names_for(keyword: str) -> list[str]:
    """A keyword plus any known alternative spellings, e.g. "vue" -> ["vue", "vue.js", "vuejs"]."""
    key = keyword.lower()
    aliases = SKILLS.get(key) or TITLES.get(key) or []
    return [keyword, *aliases]


def score_job(keywords: list[str], job_text: str) -> dict:
    """Score how well a job posting matches the user's keywords.

    The score is the percentage of keywords that appear in the job text.
    Returns {"score": 67, "matched_keywords": ["python", "vue"]}.
    """
    matched = []

    for keyword in keywords:
        capitalized_only = keyword.lower() in CAPITALIZED_ONLY
        patterns = [build_pattern(name, capitalized_only) for name in names_for(keyword)]
        if any(pattern.search(job_text) for pattern in patterns):
            matched.append(keyword)

    score = round(100 * len(matched) / len(keywords)) if keywords else 0
    return {
        "score": score,
        "matched_keywords": matched
    }
