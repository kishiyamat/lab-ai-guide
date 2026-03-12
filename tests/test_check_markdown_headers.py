#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path


def find_repo_root(start: Path) -> Path:
    cur = start.resolve()
    for parent in [cur, *cur.parents]:
        if (parent / "pyproject.toml").exists():
            return parent
    raise RuntimeError("Could not find repo root (pyproject.toml not found)")


def load_module():
    repo_root = find_repo_root(Path(__file__).parent)
    script_path = repo_root / ".github/skills/article-proofreading/scripts/check_markdown_headers.py"
    spec = importlib.util.spec_from_file_location("check_markdown_headers", script_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # dataclasses (and some typing helpers) expect the defining module to be in sys.modules
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


cmh = load_module()


REQUIRED_H2_TITLES = ["目的", "到達目標（チェック）"]


def headings_from_spec(spec: str):
    """Build headings from a compact text spec.

    Format (one per line):
        line_no | level | title
    Example:
        1 | 1 | Title
        3 | 2 | 目的
    """

    headings = []
    for raw_line in spec.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = [p.strip() for p in re.split(r"\s*\|\s*", line)]
        if len(parts) != 3:
            raise ValueError(f"Invalid heading spec line: {raw_line!r}")
        line_no_str, level_str, title = parts
        headings.append(
            cmh.Heading(level=int(level_str), title=title, line_no=int(line_no_str))
        )
    return headings


def join_messages(messages: list[str]) -> str:
    return "\n".join(messages)


def join_titles(headings) -> str:
    return "\n".join([h.title for h in headings])


def test_parse_headings_ignores_fenced_code_blocks() -> None:
    src = """
# Title

```python
# Not a heading
## Neither
```

##目的
## Purpose

## 目的
""".lstrip()
    tgt = """
Title
Purpose
目的
""".strip()

    res = join_titles(cmh.parse_headings(src))
    for line in tgt.splitlines():
        assert line in res, f"expected title: {line}\nsrc={src}\nres={res}"
    assert "Not a heading" not in res, f"should ignore fenced code\nres={res}"
    assert "Neither" not in res, f"should ignore fenced code\nres={res}"


def test_parse_headings_requires_space_after_hashes() -> None:
    src = """
# Good
##Bad
### Also good
""".lstrip()
    tgt = """
Good
Also good
""".strip()

    res = join_titles(cmh.parse_headings(src))
    for line in tgt.splitlines():
        assert line in res, f"expected title: {line}\nsrc={src}\nres={res}"
    assert "Bad" not in res, f"should require space after #'s\nres={res}"


def test_format_toc_formats_basic_toc() -> None:
    src = """
1 | 1 | Title
3 | 2 | 目的
10 | 2 | 2.1 Section
12 | 3 | 2.1.1 Sub
20 | 4 | Deep
""".strip()
    tgt = """
- 目的
- 2.1 Section
  - 2.1.1 Sub
""".strip()

    res = cmh.format_toc(headings_from_spec(src), max_level=3, show_line_numbers=False)
    for line in tgt.splitlines():
        assert line in res, f"missing: {line}\nres={res}"
    assert "Deep" not in res, f"should exclude H4+\nres={res}"
    assert "Title" not in res, f"should exclude H1\nres={res}"


def test_format_toc_formats_toc_with_line_numbers() -> None:
    src = """
1 | 1 | Title
3 | 2 | 目的
12 | 3 | 2.1.1 Sub
""".strip()
    tgt = """
- 目的 (L3)
  - 2.1.1 Sub (L12)
""".strip()

    res = cmh.format_toc(headings_from_spec(src), max_level=3, show_line_numbers=True)
    for line in tgt.splitlines():
        assert line in res, f"missing: {line}\nres={res}"


def test_infer_chapter_number_from_filename() -> None:
    src = """
docs/chapters/ch02_env.md
ch00_it.md
chapter02.md
""".strip()
    tgt = """
2
0
None
""".strip()

    res = "\n".join(
        str(cmh.infer_chapter_number_from_path(Path(p)))
        for p in src.splitlines()
    )
    assert res == tgt, f"tgt={tgt}\nres={res}"


def test_validate_headings_missing_h1_is_error() -> None:
    src = """
1 | 2 | 目的
2 | 2 | 到達目標（チェック）
""".strip()
    tgt = """
Missing H1
Very few headings
""".strip()

    errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch01_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(errors + warnings)
    for line in tgt.splitlines():
        assert line in res, f"missing: {line}\nres={res}"


def test_validate_headings_multiple_h1_is_error() -> None:
    src = """
1 | 1 | T1
10 | 1 | T2
20 | 2 | 目的
30 | 2 | 到達目標（チェック）
""".strip()
    tgt = "Multiple H1"

    errors, _warnings = cmh.validate_headings(
        Path("docs/chapters/ch01_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(errors)
    assert tgt in res, f"tgt={tgt}\nres={res}"


def test_validate_headings_required_h2_titles_are_enforced() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
""".strip()
    tgt = "Missing required H2 heading"

    errors, _warnings = cmh.validate_headings(
        Path("docs/chapters/ch01_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(errors)
    assert tgt in res, f"tgt={tgt}\nres={res}"


def test_validate_headings_meta_h2_is_excluded_from_numbering_rule() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 演習課題
5 | 2 | 課題（任意）
6 | 2 | 参考: GitHub学習項目
""".strip()
    tgt = ""  # no numbering warning expected

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch01_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert "H2 headings should use" not in res, f"unexpected numbering warning\nres={res}"


def test_validate_headings_reference_h2_is_excluded_from_numbering_rule() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 参考文献
""".strip()

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch01_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert "H2 headings should use" not in res, f"unexpected numbering warning\nres={res}"


def test_validate_headings_h2_numbering_y_overflow_warns() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
10 | 2 | 2.6 Too many
""".strip()
    tgt = "Y should be <= 5"

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch02_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert tgt in res, f"tgt={tgt}\nres={res}"


def test_validate_headings_chapter_number_mismatch_warns() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 3.1 Wrong chapter
""".strip()
    tgt = "Chapter number mismatch"

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch02_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert tgt in res, f"tgt={tgt}\nres={res}"


def test_validate_headings_h3_numbering_rule_warns_on_non_numbered() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 2.1 Section
5 | 3 | Not numbered
""".strip()
    tgt = "H3 headings should use"

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch02_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert tgt in res, f"tgt={tgt}\nres={res}"


def test_validate_headings_meta_h3_is_excluded_from_numbering_rule() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 演習課題
5 | 3 | 演習1: Sample
6 | 3 | ステップ2: Sample
""".strip()

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch02_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert "H3 headings should use" not in res, f"unexpected numbering warning\nres={res}"


def test_validate_headings_level_jump_warns() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 2.1 Section
5 | 4 | Deep
""".strip()
    tgt = """
Heading level jump
Avoid deep heading levels
""".strip()

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch02_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    for line in tgt.splitlines():
        assert line in res, f"missing: {line}\nres={res}"


def test_validate_headings_duplicate_heading_warns() -> None:
    src = """
1 | 1 | T
2 | 2 | 目的
3 | 2 | 到達目標（チェック）
4 | 2 | 2.1 Same
40 | 2 | 2.1 Same
""".strip()
    tgt = "Duplicate heading"

    _errors, warnings = cmh.validate_headings(
        Path("docs/chapters/ch02_x.md"), headings_from_spec(src), REQUIRED_H2_TITLES
    )
    res = join_messages(warnings)
    assert tgt in res, f"tgt={tgt}\nres={res}"
