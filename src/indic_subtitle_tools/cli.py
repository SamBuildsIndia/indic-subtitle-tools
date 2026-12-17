"""Command-line interface: `indic-subtitles check file.srt`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .srt import parse_srt, render_srt, validate_cues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="indic-subtitles",
        description="Validate and clean SRT subtitles for Odia, Hindi, and other Indic languages.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="report timing/overlap/reading-speed issues")
    check.add_argument("file", help="path to an .srt file (UTF-8)")
    check.add_argument("--max-cps", type=float, default=20.0,
                       help="maximum characters per second (default 20)")

    clean = sub.add_parser("renumber", help="rewrite the file with sequential cue numbers")
    clean.add_argument("file", help="path to an .srt file (UTF-8)")
    clean.add_argument("-o", "--output", help="output path (default: stdout)")

    args = parser.parse_args(argv)
    content = Path(args.file).read_text(encoding="utf-8-sig")
    try:
        cues = parse_srt(content)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.command == "check":
        issues = validate_cues(cues, max_chars_per_second=args.max_cps)
        if not issues:
            print(f"OK: {len(cues)} cues, no issues found.")
            return 0
        for issue in issues:
            print(f"cue {issue.cue_index}: [{issue.kind}] {issue.message}")
        print(f"{len(issues)} issue(s) in {len(cues)} cues.")
        return 1

    output = render_srt(cues)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
