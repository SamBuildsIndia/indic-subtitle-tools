# indic-subtitle-tools

A small, dependency-free Python tool to **validate and clean SRT subtitles**
for Odia, Hindi, and other Indic-language videos.

Regional-language creators often subtitle by hand or with auto-transcription,
and small timing mistakes — overlapping cues, cues that flash by too fast to
read, broken numbering — make videos hard to follow. This tool catches those
problems before upload.

## What it checks

- Overlapping cues and out-of-order timestamps
- Cues shorter than 800 ms
- Reading speed above a configurable characters-per-second limit
- Empty cues and cues with more than two lines
- Malformed timestamp lines

It is script-agnostic, so Odia, Devanagari, Bengali, Tamil, and other Indic
scripts all work the same way.

## Install

```bash
pip install indic-subtitle-tools
```

Or run it straight from a clone:

```bash
git clone https://github.com/<your-username>/indic-subtitle-tools
cd indic-subtitle-tools
PYTHONPATH=src python -m indic_subtitle_tools.cli check examples/sample-odia-hindi.srt
```

## Usage

```bash
# Report issues (exit code 1 if any are found)
indic-subtitles check my-video.srt

# Stricter reading-speed limit
indic-subtitles check my-video.srt --max-cps 17

# Rewrite with clean sequential cue numbers
indic-subtitles renumber my-video.srt -o my-video-clean.srt
```

Example output:

```
cue 2: [overlap] overlaps previous cue by 1000 ms
cue 2: [reading-speed] 92.5 chars/sec exceeds 20 chars/sec
2 issue(s) in 2 cues.
```

## Use as a library

```python
from indic_subtitle_tools import parse_srt, validate_cues

cues = parse_srt(open("my-video.srt", encoding="utf-8").read())
for issue in validate_cues(cues):
    print(issue.cue_index, issue.kind, issue.message)
```

## Roadmap

- WebVTT (.vtt) support
- Automatic overlap fixing with a minimum gap
- Per-script reading-speed presets (Odia / Hindi / Bengali)
- Line-length checks tuned for vertical Shorts/Reels captions

## Contributing

Issues and pull requests are welcome — especially sample subtitle files in
Odia and other Indic languages that expose parsing edge cases.

## License

MIT
