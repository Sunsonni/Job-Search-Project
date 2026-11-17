"""Find the important words and phrases in resume text, in any field.

The curated lists in skills.py only know tech terms. This module is the fallback for
everything else (nursing, finance, teaching...): it counts the words and two-word
phrases that repeat in the resume and keeps the ones that look meaningful.
"""

import re
from collections import Counter

# A term must appear at least this many times in the resume to be suggested.
MIN_MENTIONS = 2

# Links, emails and phone numbers say nothing about skills.
NOISE_PATTERN = re.compile(r"\S+@\S+|(?:https?://|www\.)\S+|linkedin\.com\S*|[\d()+\-. ]{7,}")

# A word: letters, optionally joined by hyphens or apostrophes ("medical-surgical").
WORD_PATTERN = re.compile(r"[a-z]+(?:[-'][a-z]+)*")

# Words that end a phrase. A candidate term is a run of words with none of these inside.
STOPWORDS = set(
    """
    a about above across after against all also an and any are as at be been being but by
    can could did do does during each for from had has have having he her his how i if in
    into is it its may more most my no not of on one only or other our out over per she so
    some such than that the their them then there these they this those through to under
    up use used using very was we were what when where which while who will with within
    would you your
    """.split()
)

# Words every resume has, which don't help find a job.
RESUME_FILLER = set(
    """
    experience experienced work working worked years year months month present current
    summary objective profile skills skilled education references reference university
    college school state city company team teams role roles responsible responsibilities
    including include includes various multiple well strong excellent good great new
    high level ability able known demonstrated proven results result duties duty
    january february march april june july august september october november december
    professional fictional demo test example sample license credential credentials
    """.split()
)

IGNORED_WORDS = STOPWORDS | RESUME_FILLER

MIN_WORD_LENGTH = 3


def split_into_phrases(text: str) -> list[list[str]]:
    """Break text into runs of consecutive meaningful words.

    "Provide direct nursing care for adult patients" becomes
    [["provide", "direct", "nursing", "care"], ["adult", "patients"]].
    Line breaks and punctuation also end a run, so words from different
    bullets or sentences are never paired up.
    """
    phrases = []
    cleaned = NOISE_PATTERN.sub(" ", text.lower())

    for chunk in re.split(r"[\n.,;:|•()\[\]/—–]+", cleaned):
        run = []
        for word in WORD_PATTERN.findall(chunk):
            if word in IGNORED_WORDS or len(word) < MIN_WORD_LENGTH:
                if run:
                    phrases.append(run)
                run = []
            else:
                run.append(word)
        if run:
            phrases.append(run)

    return phrases


def count_candidates(text: str) -> Counter:
    """Count every single word and every pair of neighboring words in the text."""
    counts = Counter()

    for words in split_into_phrases(text):
        counts.update(words)
        counts.update(f"{first} {second}" for first, second in zip(words, words[1:]))

    return counts


def extract_generic_terms(text: str, skip: set[str], limit: int) -> list[tuple[str, int]]:
    """The most repeated words and phrases in the text, as (term, mentions) pairs.

    `skip` holds terms that are already suggested (the curated skills and their aliases).
    Phrases beat the single words inside them: if "patient care" is chosen, "care"
    is dropped unless it is mentioned a lot more often on its own.
    """
    counts = count_candidates(text)
    candidates = [
        (term, mentions)
        for term, mentions in counts.items()
        if mentions >= MIN_MENTIONS and term not in skip
    ]
    # Most mentioned first; at equal counts prefer phrases, which are more specific.
    candidates.sort(key=lambda pair: (-pair[1], -len(pair[0].split()), pair[0]))

    phrases = [(term, mentions) for term, mentions in candidates if " " in term]

    def is_covered_by_phrase(word: str, mentions: int) -> bool:
        return any(
            word in phrase.split() and phrase_mentions * 2 >= mentions
            for phrase, phrase_mentions in phrases
        )

    chosen = [
        (term, mentions)
        for term, mentions in candidates
        if " " in term or not is_covered_by_phrase(term, mentions)
    ]
    return chosen[:limit]
