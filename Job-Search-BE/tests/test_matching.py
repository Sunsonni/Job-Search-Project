from app.services.matching import MAX_KEYWORDS, build_pattern, extract_keywords, names_for, score_job


def terms(text):
    return [keyword["term"] for keyword in extract_keywords(text)]


def test_finds_skills_and_titles_with_titles_first():
    found = extract_keywords("Software Engineer. Built apps in Python and Docker.")

    assert [(k["term"], k["kind"]) for k in found] == [
        ("software engineer", "title"),
        ("python", "skill"),
        ("docker", "skill"),
    ]


def test_counts_mentions_including_aliases_and_sorts_most_first():
    found = extract_keywords("Vue, vue.js and VueJS. Also python.")

    assert found[0] == {"term": "vue", "kind": "skill", "count": 3}


def test_symbols_in_names_are_matched():
    assert "c++" in terms("Experienced in C++ and C#.")
    assert "c#" in terms("Experienced in C++ and C#.")
    assert ".net" in terms("Built services on .NET")


def test_c_is_not_found_inside_c_plus_plus():
    assert "c" not in terms("Only C++ here")


def test_vue_is_not_counted_twice_for_vue_js():
    assert extract_keywords("Vue.js")[0]["count"] == 1


def test_short_words_need_a_capital_letter():
    assert "go" not in terms("Ready to go to market")
    assert "go" in terms("Services written in Go")
    assert "excel" not in terms("I excel at teamwork")


def test_keywords_are_capped():
    text = " ".join(["python javascript typescript java rust ruby php kotlin scala sql",
                     "bash html css vue react angular svelte docker aws git linux"])

    assert len(extract_keywords(text)) == MAX_KEYWORDS


def test_no_keywords_in_unrelated_text():
    assert extract_keywords("Loves hiking and baking.") == []


def test_build_pattern_ignores_case_unless_capitalized_only():
    assert build_pattern("python").search("PYTHON")
    assert build_pattern("go", capitalized_only=True).search("Go")
    assert not build_pattern("go", capitalized_only=True).search("go")


def test_names_for_includes_aliases():
    assert names_for("vue") == ["vue", "vue.js", "vuejs"]
    assert names_for("unknown thing") == ["unknown thing"]


def test_score_is_percentage_of_keywords_found():
    result = score_job(["python", "vue", "rust", "aws"], "Python and Vue.js role")

    assert result == {"score": 50, "matched_keywords": ["python", "vue"]}


def test_score_with_no_keywords_is_zero():
    assert score_job([], "anything") == {"score": 0, "matched_keywords": []}


def test_score_respects_capitalized_only_keywords():
    assert score_job(["go"], "ready to go")["score"] == 0
    assert score_job(["go"], "written in Go")["score"] == 100
