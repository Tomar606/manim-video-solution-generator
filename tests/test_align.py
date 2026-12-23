from align import anchor, coverage, monotonic, skel, toks


def test_skeleton_matches_across_scripts():
    # Whisper may return the same word in Devanagari or romanised
    assert skel("समझते") == skel("samajhte") == "smjht"


def test_skeleton_ignores_vowel_signs_whisper_gets_wrong():
    # "मातरा" is a common mishearing of "मात्रा": same consonants
    assert skel("मातरा") == skel("मात्रा")


def test_toks_drops_words_with_no_consonants():
    assert toks("अब आ ab") == ["b", "b"]


def test_monotonic_forces_a_minimum_gap():
    assert monotonic([1.0, 1.0, 0.5, 3.0]) == [1.0, 1.35, 1.7, 3.0]


def _words(text, start=0.0, step=0.5):
    return [{"w": w, "s": start + i * step, "e": start + i * step + 0.4}
            for i, w in enumerate(text.split())]


def test_anchor_places_lines_and_skips_absent_ones():
    words = _words("pehle hum force samjhenge phir hum torque dekhenge")
    lines = ["पहले हम फ़ोर्स समझेंगे", "फिर हम टॉर्क देखेंगे", "यह लाइन इस क्लिप में नहीं है"]
    starts, ratio, _ = anchor(lines, words)
    assert starts[0] == 0.0
    assert starts[1] == 2.0
    assert starts[2] is None
    assert 0 < ratio <= 1


def test_coverage_exposes_the_wrong_draft():
    words = _words("पहले हम फ़ोर्स समझेंगे")
    assert coverage(["पहले हम फ़ोर्स समझेंगे"], words) == 1.0
    assert coverage(["बिल्कुल अलग पाठ"], words) == 0.0
