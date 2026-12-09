from app.services.generic_terms import MIN_MENTIONS, count_candidates, extract_generic_terms, split_into_phrases
from app.services.matching import MAX_GENERIC_KEYWORDS, MAX_KEYWORDS, extract_keywords, score_job

NURSING_TEXT = """
Registered Nurse with patient assessment skills.
 • Provide patient care on a medical-surgical unit.
 • Educate patients on medication and discharge planning.
 • Document patient assessment in the electronic health record.
"""


def generic(text, skip=frozenset(), limit=10):
    return [term for term, _ in extract_generic_terms(text, set(skip), limit)]


def test_phrases_break_at_stopwords_and_punctuation():
    assert split_into_phrases("Provide direct nursing care for adult patients") == [
        ["provide", "direct", "nursing", "care"],
        ["adult", "patients"],
    ]
    assert split_into_phrases("wound care\nIV therapy") == [["wound", "care"], ["therapy"]]


def test_emails_links_and_phone_numbers_are_ignored():
    text = "jordan.taylor@example.com (314) 555-0142 linkedin.com/in/jordan-taylor"

    assert count_candidates(text) == {}


def test_terms_need_repeated_mentions():
    assert generic("Phlebotomy once.") == []
    assert "phlebotomy" in generic("Phlebotomy. Phlebotomy.")
    assert MIN_MENTIONS == 2


def test_finds_repeated_phrases_in_a_non_tech_resume():
    assert "patient assessment" in generic(NURSING_TEXT)


def test_a_phrase_replaces_the_word_inside_it():
    # "assessment" only ever appears as part of "patient assessment"
    assert "assessment" not in generic(NURSING_TEXT)


def test_a_word_stays_when_it_is_mentioned_much_more_than_its_phrase():
    text = "triage. triage. triage. triage. triage. triage. triage care. triage care."

    assert generic(text) == ["triage", "triage care"]


def test_skipped_terms_are_left_out():
    assert generic("wound. wound.", skip={"wound"}) == []


def test_limit_is_respected():
    assert len(generic("wound. wound. triage. triage. sepsis. sepsis.", limit=2)) == 2


def test_resume_filler_words_are_not_suggested():
    assert generic("Experience with years of experience, experience.") == []


def test_extract_keywords_adds_generic_terms_after_curated_ones():
    found = extract_keywords("Python developer. " + NURSING_TEXT)

    assert found[0] == {"term": "python", "kind": "skill", "count": 1}
    assert {"term": "patient assessment", "kind": "term", "count": 2} in found
    assert [k["kind"] for k in found] == sorted(
        (k["kind"] for k in found), key=["title", "skill", "term"].index
    )


def test_generic_terms_are_limited_and_total_stays_capped():
    text = " ".join(f"word{chr(97 + i)}x wordy{chr(97 + i)}x" for i in range(26))
    text = (text + " ") * 2

    found = extract_keywords(text)

    assert len([k for k in found if k["kind"] == "term"]) <= MAX_GENERIC_KEYWORDS
    assert len(found) <= MAX_KEYWORDS


def test_generic_terms_can_score_jobs():
    result = score_job(["patient assessment", "nursing"], "RN role: patient assessment and care")

    assert result == {"score": 50, "matched_keywords": ["patient assessment"]}
