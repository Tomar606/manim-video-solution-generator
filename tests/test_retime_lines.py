from retime_lines import FLOOR, retime, usable


def _words(text, start=0.0, step=0.5):
    return [{"w": w, "s": round(start + i * step, 2), "e": round(start + i * step + 0.4, 2)}
            for i, w in enumerate(text.split())]


def test_usable_drops_words_that_swallowed_a_stretch_of_speech():
    words = [{"w": "a", "s": 0.0, "e": 0.3}, {"w": "b", "s": 1.0, "e": 12.4}]
    assert [w["w"] for w in usable(words)] == ["a"]


def test_lines_move_onto_the_spoken_words():
    # srt times are about 0.6s late; the audio is the authority
    words = _words("पहले हम फ़ोर्स समझेंगे", 0.0) + _words("फिर हम टॉर्क देखेंगे", 3.0)
    lines = [{"start": 0.6, "end": 2.6, "text": "पहले हम फ़ोर्स समझेंगे"},
             {"start": 3.6, "end": 5.6, "text": "फिर हम टॉर्क देखेंगे"}]
    out, report = retime(lines, words, tail=0.25)
    assert [l["start"] for l in out] == [0.0, 3.0]
    # end = last spoken word + tail
    assert out[0]["end"] == 1.9 + 0.25
    assert report["placed"] == 2 and report["total"] == 2


def test_a_line_that_cannot_be_placed_keeps_its_srt_time():
    words = _words("पहले हम फ़ोर्स समझेंगे", 0.0)
    lines = [{"start": 0.2, "end": 2.0, "text": "पहले हम फ़ोर्स समझेंगे"},
             {"start": 2.5, "end": 4.0, "text": "बिल्कुल अलग पाठ यहाँ"}]
    out, report = retime(lines, words)
    assert out[1]["start"] == 2.5
    assert report["placed"] == 1


def test_captions_never_overlap_and_respect_the_floor():
    words = _words("एक दो तीन चार पांच छह सात आठ", 0.0, 0.3)
    lines = [{"start": 0.0, "end": 0.6, "text": "एक दो"},
             {"start": 0.6, "end": 1.2, "text": "तीन चार"},
             {"start": 1.2, "end": 1.8, "text": "पांच छह"},
             {"start": 1.8, "end": 2.4, "text": "सात आठ"}]
    out, _ = retime(lines, words)
    for a, b in zip(out, out[1:]):
        assert a["end"] <= b["start"]
    assert all(l["end"] - l["start"] >= FLOOR - 1e-9 for l in out)
