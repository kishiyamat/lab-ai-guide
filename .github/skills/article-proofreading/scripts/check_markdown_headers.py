#!/usr/bin/env python3
"""Check Markdown headings (header structure) for this repository.

This script is intentionally dependency-free (stdlib only).

Typical usage:
  python .github/skills/article-proofreading/scripts/check_markdown_headers.py \
    --mode chapter docs/chapters/ch02_env_and_tools.md

Exit codes:
  0: OK (no errors)
  1: Validation errors found
  2: Unexpected failure (e.g., file read error)
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    line_no: int


FENCE_PREFIXES = ("```", "~~~")


CHAPTER_FILENAME_RE = re.compile(r"^ch(?P<chapter_no>\d{2})_.*\.md$", re.IGNORECASE)


def infer_chapter_number_from_path(file_path: Path) -> int | None:
    """Infer chapter number from filenames like 'ch02_env_and_tools.md'."""

    m = CHAPTER_FILENAME_RE.match(file_path.name)
    if not m:
        return None
    try:
        return int(m.group("chapter_no"), 10)
    except ValueError:
        return None


H2_NUMBERED_RE = re.compile(r"^(?P<x>\d+)\.(?P<y>\d+)\s+.+$")
H3_NUMBERED_RE = re.compile(r"^(?P<x>\d+)\.(?P<y>\d+)\.(?P<z>\d+)\s+.+$")


META_H2_RE = re.compile(
    r"^(本章の|学習ロードマップ|学習モジュール|OS別|参考\s*[:：]|参考文献|演習|課題\s*\(|課題（|本章のまとめ)"
)

META_H3_RE = re.compile(r"^(演習\d+\s*[:：]|ステップ\d+\s*[:：])")


def parse_headings(markdown_text: str) -> list[Heading]:
    """Parse ATX-style headings (#, ##, ...) while ignoring fenced code blocks."""

    headings: list[Heading] = []
    in_fence = False
    fence_marker = ""

    for idx, raw_line in enumerate(markdown_text.splitlines(), start=1):
        line = raw_line.rstrip("\n")
        stripped = line.lstrip()

        if stripped.startswith(FENCE_PREFIXES):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue

        if in_fence:
            continue

        if not stripped.startswith("#"):
            continue

        # ATX heading: 1-6 #'s followed by a space
        hash_count = 0
        for ch in stripped:
            if ch == "#":
                hash_count += 1
            else:
                break

        if not (1 <= hash_count <= 6):
            continue

        rest = stripped[hash_count:]
        if not rest.startswith(" "):
            continue

        title = rest.strip()
        # Drop trailing ATX closing sequence " ###"
        if title.endswith("#"):
            title = title.rstrip("#").rstrip()

        if title:
            headings.append(Heading(level=hash_count, title=title, line_no=idx))

    return headings


def format_toc(
    headings: list[Heading],
    *,
    max_level: int = 3,
    show_line_numbers: bool = False,
    skip_h1: bool = True,
) -> str:
    """Format a simple Markdown ToC from parsed headings.

    Notes:
    - This ToC is meant for authors/reviewers to inspect the chapter structure.
    - It does not attempt to create stable anchor links (GitHub anchors depend on renderer rules).
    """

    lines: list[str] = []
    for h in headings:
        if skip_h1 and h.level == 1:
            continue
        if h.level > max_level:
            continue

        indent = "  " * max(0, h.level - 2)
        suffix = f" (L{h.line_no})" if show_line_numbers else ""
        lines.append(f"{indent}- {h.title}{suffix}")

    return "\n".join(lines)


def validate_headings(
    file_path: Path,
    headings: list[Heading],
    required_h2_titles: list[str],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    h1 = [h for h in headings if h.level == 1]
    if len(h1) == 0:
        errors.append("Missing H1 heading (# ...).")
    elif len(h1) > 1:
        errors.append(
            "Multiple H1 headings found. Keep a single top-level title: "
            + ", ".join(f"L{h.line_no}:{h.title!r}" for h in h1)
        )

    # Required H2 headings
    h2_titles = {h.title for h in headings if h.level == 2}
    for required in required_h2_titles:
        if required not in h2_titles:
            errors.append(f"Missing required H2 heading: '## {required}'")

    # Prefer keeping headings at H3 depth or shallower
    too_deep = [h for h in headings if h.level >= 4]
    for h in too_deep:
        warnings.append(
            f"Avoid deep heading levels (H4+). Consider restructuring at L{h.line_no}: H{h.level} '{h.title}'."
        )

    # Chapter numbering conventions (warn-only to avoid breaking existing content)
    chapter_no = infer_chapter_number_from_path(file_path)
    required_h2_set = set(required_h2_titles)

    numbered_h2: list[tuple[Heading, int, int]] = []
    for h in (hh for hh in headings if hh.level == 2):
        if h.title in required_h2_set:
            continue

        # Allow common meta sections to be unnumbered (they are not part of X.1..X.5 pillars)
        if META_H2_RE.match(h.title):
            continue

        m = H2_NUMBERED_RE.match(h.title)
        if not m:
            warnings.append(
                "H2 headings should use 'X.Y' numbering (e.g., '## 2.3 ...') for chapter structure: "
                f"L{h.line_no}:{h.title!r}"
            )
            continue

        x = int(m.group("x"))
        y = int(m.group("y"))
        numbered_h2.append((h, x, y))

        if y > 5:
            warnings.append(
                f"Too many H2 sections (Y should be <= 5). Found {x}.{y} at L{h.line_no}: {h.title!r}"
            )

        if chapter_no is not None and x != chapter_no:
            warnings.append(
                f"Chapter number mismatch: filename suggests chapter {chapter_no} but heading uses X={x} at L{h.line_no}: {h.title!r}"
            )

    # If there are many H2 pillars, suggest merging/splitting
    if len(numbered_h2) > 5:
        warnings.append(
            f"Many numbered H2 headings found ({len(numbered_h2)}). Consider merging sections or splitting into another chapter."
        )

    for h in (hh for hh in headings if hh.level == 3):
        if META_H3_RE.match(h.title):
            continue

        m = H3_NUMBERED_RE.match(h.title)
        if not m:
            warnings.append(
                "H3 headings should use 'X.Y.Z' numbering (e.g., '### 2.3.1 ...') when used: "
                f"L{h.line_no}:{h.title!r}"
            )
            continue

        x = int(m.group("x"))
        y = int(m.group("y"))
        z = int(m.group("z"))
        if y > 5:
            warnings.append(
                f"H3 Y should be <= 5. Found {x}.{y}.{z} at L{h.line_no}: {h.title!r}"
            )
        if z > 5:
            warnings.append(
                f"Too many H3 subsections (Z should be <= 5). Found {x}.{y}.{z} at L{h.line_no}: {h.title!r}"
            )
        if chapter_no is not None and x != chapter_no:
            warnings.append(
                f"Chapter number mismatch in H3: filename suggests chapter {chapter_no} but heading uses X={x} at L{h.line_no}: {h.title!r}"
            )

    # Level jumps: e.g., H2 -> H4 is usually an error in structure
    prev_level: int | None = None
    for h in headings:
        if prev_level is not None and h.level > prev_level + 1:
            warnings.append(
                f"Heading level jump at L{h.line_no}: '{h.title}' (H{prev_level} -> H{h.level})."
            )
        prev_level = h.level

    # Duplicates can make links/TOC confusing
    seen: set[tuple[int, str]] = set()
    for h in headings:
        key = (h.level, h.title)
        if key in seen:
            warnings.append(f"Duplicate heading at L{h.line_no}: H{h.level} '{h.title}'")
        else:
            seen.add(key)

    # Basic sanity: chapter files are expected to have at least a few headings
    if file_path.suffix.lower() == ".md" and len(headings) < 3:
        warnings.append("Very few headings found; consider adding structure for readability.")

    return errors, warnings


def print_report(file_path: Path, headings: list[Heading], errors: list[str], warnings: list[str]) -> None:
    rel = str(file_path)
    print(f"== {rel} ==")
    if headings:
        print(f"Headings: {len(headings)}")
    else:
        print("Headings: 0")

    for msg in errors:
        print(f"ERROR: {msg}")
    for msg in warnings:
        print(f"WARN: {msg}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate Markdown header structure.")
    parser.add_argument("paths", nargs="+", help="Markdown file(s) or directories")
    parser.add_argument(
        "--mode",
        choices=["chapter", "generic"],
        default="chapter",
        help="Validation profile. 'chapter' requires this repo's chapter headings.",
    )
    parser.add_argument(
        "--required-h2",
        action="append",
        default=None,
        help="Additional required H2 titles (repeatable). Example: --required-h2 'この章の方針（先に宣言）'",
    )
    parser.add_argument(
        "--toc",
        action="store_true",
        help="Print a simple Markdown table-of-contents (for structure review).",
    )
    parser.add_argument(
        "--toc-max-level",
        type=int,
        default=3,
        help="Maximum heading level to include in ToC (default: 3).",
    )
    parser.add_argument(
        "--toc-show-lines",
        action="store_true",
        help="Include line numbers in ToC output.",
    )
    args = parser.parse_args(argv)

    # Expand files
    input_paths = [Path(p) for p in args.paths]
    files: list[Path] = []
    for p in input_paths:
        if p.is_dir():
            files.extend(sorted(p.rglob("*.md")))
        else:
            files.append(p)

    required_h2_titles: list[str] = []
    if args.mode == "chapter":
        required_h2_titles.extend(["目的", "到達目標（チェック）"])

    if args.required_h2:
        required_h2_titles.extend(args.required_h2)

    any_errors = False
    for file_path in files:
        try:
            text = file_path.read_text(encoding="utf-8")
        except Exception as exc:  # noqa: BLE001
            print(f"== {file_path} ==")
            print(f"ERROR: Failed to read file: {exc}")
            return 2

        headings = parse_headings(text)
        errors, warnings = validate_headings(file_path, headings, required_h2_titles)

        if args.toc:
            toc = format_toc(
                headings,
                max_level=args.toc_max_level,
                show_line_numbers=args.toc_show_lines,
            )
            print(f"== {file_path} (ToC) ==")
            if toc:
                print(toc)
            else:
                print("(empty)")

        print_report(file_path, headings, errors, warnings)
        if errors:
            any_errors = True

    return 1 if any_errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
