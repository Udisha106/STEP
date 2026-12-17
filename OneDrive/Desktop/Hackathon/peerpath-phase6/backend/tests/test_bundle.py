import make_bundle

L = ["en", "hi", "ta", "te"]
GOOD = {"keywords": ["leaf"], "simple": {l: "Leaves use photosynthesis." for l in L},
        "quiz": {"question": {l: "Q" for l in L}, "options": {l: ["a", "b", "c"] for l in L}, "answer": 1}}


def test_good_card():
    assert make_bundle.check_card(GOOD, ["photosynthesis"]) == []


def test_translated_term_and_broken_shape():
    bad = {**GOOD, "simple": {**GOOD["simple"], "hi": "पत्तियाँ प्रकाश संश्लेषण करती हैं"}}
    assert "hi changed terms: photosynthesis" in make_bundle.check_card(bad, ["photosynthesis"])
    assert make_bundle.check_card({"simple": "x"}, []) == ["wrong shape"]
