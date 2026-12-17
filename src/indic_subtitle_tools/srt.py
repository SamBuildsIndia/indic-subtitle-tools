"""Parse, validate, and render SubRip (.srt) subtitle files.

The validator is deliberately script-agnostic: it works the same for
Odia, Hindi (Devanagari), and other Indic scripts because it checks
timing, ordering, and reading speed rather than language content.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_TIMESTAMP = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*"
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)


@dataclass
class Cue:
    index: int
    start_ms: int
    end_ms: int
    text: str

    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms

    @property
    def chars_per_second(self) -> float:
        if self.duration_ms <= 0:
            return float("inf")
        visible = len(self.text.replace("\n", " "))
        return visible / (self.duration_ms / 1000)


@dataclass
class Issue:
    cue_index: int
    kind: str
    message: str


def _to_ms(hours: str, minutes: str, seconds: str, millis: str) -> int:
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def _format_ms(ms: int) -> str:
    if ms < 0:
        raise ValueError("timestamp cannot be negative")
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def parse_srt(content: str) -> list[Cue]:
    """Parse SRT text into cues. Raises ValueError on malformed blocks."""
    content = content.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not content:
        return []
    cues: list[Cue] = []
    for block in re.split(r"\n\s*\n", content):
        lines = [line for line in block.split("\n")]
        if not lines:
            continue
        # First line is normally the numeric index; tolerate its absence.
        if lines[0].strip().isdigit():
            index = int(lines[0].strip())
            lines = lines[1:]
        else:
            index = len(cues) + 1
        if not lines:
            raise ValueError(f"cue {index}: missing timestamp line")
        match = _TIMESTAMP.search(lines[0])
        if not match:
            raise ValueError(f"cue {index}: invalid timestamp line: {lines[0]!r}")
        start = _to_ms(*match.groups()[:4])
        end = _to_ms(*match.groups()[4:])
        text = "\n".join(lines[1:]).strip()
        cues.append(Cue(index=index, start_ms=start, end_ms=end, text=text))
    return cues


def render_srt(cues: list[Cue]) -> str:
    """Render cues back to SRT text, renumbering from 1."""
    blocks = []
    for position, cue in enumerate(cues, start=1):
        blocks.append(
            f"{position}\n{_format_ms(cue.start_ms)} --> {_format_ms(cue.end_ms)}\n{cue.text}"
        )
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def validate_cues(
    cues: list[Cue],
    *,
    max_chars_per_second: float = 20.0,
    min_duration_ms: int = 800,
    max_lines: int = 2,
) -> list[Issue]:
    """Check timing, overlaps, ordering, and reading speed."""
    issues: list[Issue] = []
    previous: Cue | None = None
    for cue in cues:
        if cue.end_ms <= cue.start_ms:
            issues.append(Issue(cue.index, "timing", "end time is not after start time"))
        elif cue.duration_ms < min_duration_ms:
            issues.append(
                Issue(cue.index, "duration", f"cue is only {cue.duration_ms} ms long")
            )
        if not cue.text:
            issues.append(Issue(cue.index, "empty", "cue has no text"))
        if cue.text.count("\n") + 1 > max_lines and cue.text:
            issues.append(
                Issue(cue.index, "lines", f"cue has more than {max_lines} lines")
            )
        if cue.chars_per_second > max_chars_per_second:
            issues.append(
                Issue(
                    cue.index,
                    "reading-speed",
                    f"{cue.chars_per_second:.1f} chars/sec exceeds "
                    f"{max_chars_per_second:.0f} chars/sec",
                )
            )
        if previous is not None:
            if cue.start_ms < previous.start_ms:
                issues.append(Issue(cue.index, "order", "cue starts before previous cue"))
            elif cue.start_ms < previous.end_ms:
                issues.append(
                    Issue(
                        cue.index,
                        "overlap",
                        f"overlaps previous cue by {previous.end_ms - cue.start_ms} ms",
                    )
                )
        previous = cue
    return issues
