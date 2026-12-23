from lines_from_srt import MAX_WORDS, parse, split_cue, tidy

SRT = """1
00:00:01,000 --> 00:00:04,500
विटामिन B twelve की कमी से
pernicious anaemia होता है।

2
00:00:05,000 --> 00:00:06,000
आंसर स्क्रीन पर है
"""


def test_parse_reads_times_and_joins_display_lines():
    cues = parse(SRT)
    assert len(cues) == 2
    a, b, text = cues[0]
    assert (a, b) == (1.0, 4.5)
    assert "\n" not in text and text.startswith("विटामिन B₁₂")


def test_tidy_uses_subscripts_and_keeps_english_words_latin():
    assert tidy("vitamin B six") == "विटामिन B₆"
    assert tidy("B 12") == "B₁₂"
    assert tidy("आंसर स्क्रीन पर है") == "answer screen पर है"


def test_tidy_turns_em_and_en_dashes_into_hyphens():
    assert tidy("पहला \u2014 दूसरा") == "पहला - दूसरा"
    assert "\u2013" not in tidy("एक\u2013दो")


def test_split_cue_keeps_lines_short_and_covers_the_whole_cue():
    text = " ".join(f"शब्द{i}" for i in range(25))
    parts = split_cue(10.0, 19.0, text)
    assert len(parts) > 1
    assert all(len(p["text"].split()) <= MAX_WORDS + 3 for p in parts)
    assert parts[0]["start"] == 10.0
    assert abs(parts[-1]["end"] - 19.0) < 0.02
    for a, b in zip(parts, parts[1:]):
        assert abs(a["end"] - b["start"]) < 0.02


def test_split_cue_prefers_sentence_breaks():
    text = "यह पहला वाक्य है जो काफ़ी लंबा है। यह दूसरा वाक्य है जो भी लंबा है।"
    parts = split_cue(0.0, 6.0, text)
    assert [p["text"] for p in parts] == ["यह पहला वाक्य है जो काफ़ी लंबा है।",
                                          "यह दूसरा वाक्य है जो भी लंबा है।"]


def test_no_caption_opens_on_a_stray_hyphen():
    text = tidy("पहले हम ये देखेंगे कि क्या होता है \u2014 फिर हम आगे बढ़ेंगे और समझेंगे")
    parts = split_cue(0.0, 6.0, text)
    assert not any(p["text"].startswith("-") for p in parts)
