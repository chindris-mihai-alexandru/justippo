import re

with open("backend/tests/unit/test_classification_service.py", "r") as f:
    content = f.read()

old_test = """def test_default_language_fallback_french() -> None:
    result = svc.default_classification(
        "Une attestation pour le titre de séjour avec les documents"
    )
    assert result.language_code == "fr"
"""

new_test = """@pytest.mark.parametrize(
    "text, expected_lang, expected_quality",
    [
        ("Ein Antrag auf Aufenthalt", "de", 0.2),
        ("Der schnelle braune Fuchs " * 10 + "aufenthalt", "de", 0.5),
        ("Une attestation pour le titre de séjour avec les documents", "fr", 0.2),
        ("Le chat " * 15 + "séjour", "fr", 0.5),
        ("The certificate application", "en", 0.2),
        ("The quick brown fox " * 10 + "application", "en", 0.5),
        ("Just some random gibberish xyz abc", "und", 0.2),
        ("Lorem ipsum dolor sit amet " * 10, "und", 0.5),
    ],
)
def test_default_language_fallback(text: str, expected_lang: str, expected_quality: float) -> None:
    result = svc.default_classification(text)
    assert result.language_code == expected_lang
    assert result.quality_score == expected_quality
"""

if old_test in content:
    new_content = content.replace(old_test, new_test)
    with open("backend/tests/unit/test_classification_service.py", "w") as f:
        f.write(new_content)
    print("Successfully replaced the test.")
else:
    print("Could not find the old test in the file.")
