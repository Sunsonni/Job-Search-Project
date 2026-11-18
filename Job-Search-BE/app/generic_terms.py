"""Find the important words and phrases in resume text, in any field.

The curated lists in skills.py only know tech terms. This module is the fallback for
everything else (nursing, finance, teaching...): it counts the words and two-word
phrases that repeat in the resume and keeps the ones that look meaningful.
"""

import re
from collections import Counter

# A term must appear at least this many times in the resume to be suggested.
# Something mentioned once is probably not a core skill.
MIN_MENTIONS = 2

# Words shorter than this (like "rn" or "of") are ignored.
MIN_WORD_LENGTH = 3

# Things that look like text but say nothing about skills. Each line removes one kind:
EMAIL = r"\S+@\S+"  # jordan@example.com
WEBSITE = r"(?:https?://|www\.)\S+"  # https://... or www....
LINKEDIN = r"linkedin\.com\S*"  # linkedin.com/in/someone
PHONE_NUMBER = r"[\d()+\-. ]{7,}"  # a run of 7+ digits, spaces, dashes, brackets
NOISE_PATTERN = re.compile("|".join([EMAIL, WEBSITE, LINKEDIN, PHONE_NUMBER]))

# What counts as one word: letters, optionally joined by a hyphen or apostrophe
# so "medical-surgical" stays one word.
WORD_PATTERN = re.compile(r"[a-z]+(?:[-'][a-z]+)*")

# Characters that end a chunk of text: line breaks, periods, commas, bullets, and so on.
# Words on opposite sides of one of these are never paired into a phrase.
CHUNK_SEPARATORS = r"[\n.,;:|•()\[\]/—–]+"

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


def is_meaningful(word: str) -> bool:
    """True for a word that could be part of a skill, False for filler like "the"."""
    return len(word) >= MIN_WORD_LENGTH and word not in IGNORED_WORDS


def split_into_phrases(text: str) -> list[list[str]]:
    """Break text into runs of consecutive meaningful words.

    "Provide direct nursing care for adult patients" becomes
    [["provide", "direct", "nursing", "care"], ["adult", "patients"]]
    because "for" is a stopword, so it ends the first run.
    """
    text = NOISE_PATTERN.sub(" ", text.lower())

    phrases = []
    for chunk in re.split(CHUNK_SEPARATORS, text):
        current_run = []

        for word in WORD_PATTERN.findall(chunk):
            if is_meaningful(word):
                current_run.append(word)
            else:
                # A filler word ends the run, so save it and start a new one.
                if current_run:
                    phrases.append(current_run)
                current_run = []

        if current_run:
            phrases.append(current_run)

    return phrases


def count_candidates(text: str) -> Counter:
    """Count every single word and every two-word phrase in the text.

    For the run ["patient", "care", "plan"] this counts:
      "patient", "care", "plan", "patient care", "care plan"
    """
    counts = Counter()

    for words in split_into_phrases(text):
        # Single words
        for word in words:
            counts[word] += 1

        # Two-word phrases: pair each word with the one right after it.
        for position in range(len(words) - 1):
            two_words = f"{words[position]} {words[position + 1]}"
            counts[two_words] += 1

    return counts


def is_phrase(term: str) -> bool:
    return " " in term


def extract_generic_terms(text: str, skip: set[str], limit: int) -> list[tuple[str, int]]:
    """The most repeated words and phrases in the text, as (term, mentions) pairs.

    `skip` holds terms we already suggest from the curated lists, so we don't repeat them.

    A phrase wins over the single words inside it. If "patient assessment" is mentioned
    3 times, then "assessment" (also 3 times) is redundant and left out. A word is only
    kept if it shows up much more often on its own than inside the phrase.
    """
    # Step 1: keep terms that are repeated enough and not already suggested.
    candidates = []
    for term, mentions in count_candidates(text).items():
        if mentions >= MIN_MENTIONS and term not in skip:
            candidates.append((term, mentions))

    # Step 2: most mentioned first. When counts tie, phrases come before single words
    # because they are more specific, then alphabetical so the order never changes.
    def sort_order(candidate):
        term, mentions = candidate
        number_of_words = len(term.split())
        return (-mentions, -number_of_words, term)

    candidates.sort(key=sort_order)

    # Step 3: drop single words that a phrase already covers.
    phrases = [candidate for candidate in candidates if is_phrase(candidate[0])]

    results = []
    for term, mentions in candidates:
        if is_phrase(term) or not is_covered_by_a_phrase(term, mentions, phrases):
            results.append((term, mentions))

    return results[:limit]


def is_covered_by_a_phrase(word: str, word_mentions: int, phrases: list[tuple[str, int]]) -> bool:
    """True if some phrase containing `word` is mentioned at least half as often.

    Example: word "assessment" (3 mentions) is covered by "patient assessment" (3),
    but "patient" (12 mentions) is not covered by "patient assessment" (3).
    """
    for phrase, phrase_mentions in phrases:
        word_is_in_phrase = word in phrase.split()
        phrase_is_common_enough = phrase_mentions * 2 >= word_mentions
        if word_is_in_phrase and phrase_is_common_enough:
            return True
    return False
