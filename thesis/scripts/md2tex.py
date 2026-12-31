#!/usr/bin/env python3
"""Convert Markdown chapter drafts (chapters/content/*.md) to LaTeX (chapters/*.tex).

Zero external dependencies (Python stdlib only).
Usage:
    python scripts/md2tex.py chapters/content/01_overview.md chapters/01_overview.tex
    python scripts/md2tex.py chapters/content/01_overview.md   # writes chapters/01_overview.tex
"""
import re
import sys
from pathlib import Path

TEX_ESCAPE = [
    ("\\", r"\textbackslash{}"),
    ("&", r"\&"),
    ("%", r"\%"),
    ("$", r"\$"),
    ("#", r"\#"),
    ("_", r"\_"),
    ("{", r"\{"),
    ("}", r"\}"),
    ("~", r"\textasciitilde{}"),
    ("^", r"\textasciicircum{}"),
]


def escape_tex(text: str) -> str:
    for ch, rep in TEX_ESCAPE:
        text = text.replace(ch, rep)
    return text


def format_inline(text: str) -> str:
    placeholders: list[str] = []

    def stash(latex: str) -> str:
        idx = len(placeholders)
        placeholders.append(latex)
        return f"\x00PH{idx}\x00"

    # Inline code first so special chars inside backticks stay literal
    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(rf"\texttt{{{escape_tex(m.group(1))}}}"),
        text,
    )
    # Links [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: stash(rf"\href{{{m.group(2)}}}{{{escape_tex(m.group(1))}}}"),
        text,
    )
    # Bold **...**
    text = re.sub(
        r"\*\*([^*]+)\*\*",
        lambda m: stash(rf"\textbf{{{escape_tex(m.group(1))}}}"),
        text,
    )
    # Italic *...*
    text = re.sub(
        r"\*([^*]+)\*",
        lambda m: stash(rf"\textit{{{escape_tex(m.group(1))}}}"),
        text,
    )

    text = escape_tex(text)
    for idx, latex in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", latex)
    return text


def parse_table_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def md_to_tex(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = ["%! TEX root = ../main.tex", ""]
    i = 0
    list_stack: list[str] = []

    def close_lists(target_depth: int = 0) -> None:
        while len(list_stack) > target_depth:
            out.append(rf"\end{{{list_stack.pop()}}}")

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            close_lists()
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            opt = f"[language={lang}]" if lang else ""
            out.append(rf"\begin{{lstlisting}}{opt}")
            out.extend(code_lines)
            out.append(r"\end{lstlisting}")
            out.append("")
            i += 1
            continue

        # Blank line
        if not stripped:
            close_lists()
            out.append("")
            i += 1
            continue

        # Headings (# -> section, ## -> subsection, ### -> subsubsection, #### -> paragraph)
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            close_lists()
            lvl = len(hm.group(1))
            title = format_inline(hm.group(2))
            cmd = {1: "section", 2: "subsection", 3: "subsubsection", 4: "paragraph"}[lvl]
            out.append(rf"\{cmd}{{{title}}}")
            out.append("")
            i += 1
            continue

        # Image: ![caption](path)
        im = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if im:
            close_lists()
            cap, path = format_inline(im.group(1)), im.group(2)
            out.append(r"\begin{figure}[H]")
            out.append(r"    \centering")
            out.append(rf"    \includegraphics[width=0.92\textwidth]{{{path}}}")
            if cap:
                out.append(rf"    \caption{{{cap}}}")
            out.append(r"\end{figure}")
            out.append("")
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            close_lists()
            headers = [format_inline(c) for c in parse_table_row(lines[i])]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([format_inline(c) for c in parse_table_row(lines[i])])
                i += 1
            cols = " ".join(["Y"] * len(headers))
            out.append(r"\begin{table}[H]")
            out.append(rf"\begin{{tabularx}}{{\textwidth}}{{@{{}} {cols} @{{}}}}")
            out.append(r"\toprule")
            out.append(" & ".join(rf"\textbf{{{h}}}" for h in headers) + r" \\")
            out.append(r"\midrule")
            for r in rows:
                out.append(" & ".join(r) + r" \\")
            out.append(r"\bottomrule")
            out.append(r"\end{tabularx}")
            out.append(r"\end{table}")
            out.append("")
            continue

        # Unordered list item (- or + or *)
        lm = re.match(r"^(\s*)[-+*]\s+(.*)$", line)
        if lm:
            indent = len(lm.group(1))
            depth = 2 if indent >= 2 else 1
            while len(list_stack) > depth:
                out.append(rf"\end{{{list_stack.pop()}}}")
            while len(list_stack) < depth:
                out.append(r"\begin{itemize}")
                list_stack.append("itemize")
            out.append(rf"    \item {format_inline(lm.group(2))}")
            i += 1
            continue

        # Ordered list item (1. ...)
        om = re.match(r"^(\s*)\d+\.\s+(.*)$", line)
        if om:
            if not list_stack or list_stack[-1] != "enumerate":
                close_lists()
                out.append(r"\begin{enumerate}")
                list_stack.append("enumerate")
            out.append(rf"    \item {format_inline(om.group(2))}")
            i += 1
            continue

        # Plain paragraph
        close_lists()
        out.append(format_inline(stripped))
        i += 1

    close_lists()
    return "\n".join(out).rstrip() + "\n"


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/md2tex.py <input.md> [output.tex]", file=sys.stderr)
        sys.exit(1)
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) >= 3 else src.parent.parent / f"{src.stem}.tex"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(md_to_tex(src.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"Converted {src} -> {dst}")


if __name__ == "__main__":
    main()
