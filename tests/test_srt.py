import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from indic_subtitle_tools import parse_srt, render_srt, validate_cues

SAMPLE = """1
00:00:01,000 --> 00:00:03,500
ନମସ୍କାର, ଆଜି ଆମେ ଶିଖିବା।

2
00:00:03,500 --> 00:00:06,000
नमस्ते, आज हम सीखेंगे।
"""


def test_parse_and_render_round_trip():
    cues = parse_srt(SAMPLE)
    assert len(cues) == 2
    assert cues[0].start_ms == 1000
    assert cues[1].text.startswith("नमस्ते")
    assert parse_srt(render_srt(cues))[0].text == cues[0].text


def test_clean_file_has_no_issues():
    assert validate_cues(parse_srt(SAMPLE)) == []


def test_overlap_and_fast_cue_are_flagged():
    bad = """1
00:00:01,000 --> 00:00:04,000
पहली पंक्ति

2
00:00:03,000 --> 00:00:03,400
यह बहुत तेज़ी से गुज़रने वाली लंबी पंक्ति है
"""
    kinds = {issue.kind for issue in validate_cues(parse_srt(bad))}
    assert "overlap" in kinds
    assert "reading-speed" in kinds


def test_malformed_timestamp_raises():
    try:
        parse_srt("1\nnot a timestamp\nhello\n")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
