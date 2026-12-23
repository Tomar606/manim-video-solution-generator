import json

from dash_gate import check, fix

EM, EN = "\u2014", "\u2013"


def _project(tmp_path, beats, lines=None):
    (tmp_path / "beats.json").write_text(json.dumps(beats, ensure_ascii=False), encoding="utf-8")
    if lines is not None:
        (tmp_path / "lines_part1.json").write_text(json.dumps(lines, ensure_ascii=False),
                                                   encoding="utf-8")
    return tmp_path


def test_flags_a_dash_in_on_screen_text(tmp_path):
    p = _project(tmp_path, [{"title": f"Ohm {EM} the law", "reason": "fine"}])
    bad = check(p)
    assert len(bad) == 1 and "em dash" in bad[0] and "title" in bad[0]


def test_ignores_director_notes(tmp_path):
    p = _project(tmp_path, [{"title": "Ohm", "reason": f"slow {EM} calm", "brief": f"a{EN}b"}])
    assert check(p) == []


def test_every_caption_line_counts_as_on_screen(tmp_path):
    p = _project(tmp_path, [], lines=[{"start": 0, "end": 1, "text": f"a {EN} b"}])
    assert any("en dash" in b for b in check(p))


def test_hyphen_and_danda_pass(tmp_path):
    p = _project(tmp_path, [{"caption": "x-ray। ठीक है"}])
    assert check(p) == []


def test_fix_replaces_dashes_and_the_gate_then_passes(tmp_path):
    p = _project(tmp_path, [{"heading": f"V {EM} IR", "reason": f"keep {EM} this"}])
    assert fix(p) == 1
    assert check(p) == []
    data = json.loads((p / "beats.json").read_text(encoding="utf-8"))
    assert data[0]["heading"] == "V, IR"
    assert EM in data[0]["reason"]          # notes are left alone
