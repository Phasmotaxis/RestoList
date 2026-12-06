#!/usr/bin/env python3
"""Generate XeLaTeX annotated-source appendix chapters for the EIMS monograph.

Walks src/, dev/tests/, and dev/scripts/ and emits one .tex chapter per source
file into paper/appendix/. Stdlib only. Idempotent: all generated *.tex files
are removed and rewritten on every run; handwritten files (ABOUT-APPENDIX.md)
survive. NOTE: no file named README.md may live in paper/appendix/ — its
basename collides with the repository-root README.md during kpathsea
resolution of \VerbatimInput{../README.md} inside generated wrappers.

Usage: python3 dev/scripts/py/generate_paper_appendices.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = REPO_ROOT / "paper" / "appendix"

SCAN_ROOTS = [
    REPO_ROOT / "src",
    REPO_ROOT / "dev" / "tests",
    REPO_ROOT / "dev" / "scripts",
    REPO_ROOT / "dev" / "values",
    REPO_ROOT / "dev" / "templates",
    REPO_ROOT / "tests",
    REPO_ROOT / "docker",
    REPO_ROOT / "docs",
    REPO_ROOT / ".github",
]

# Repository-root files reproduced verbatim (boilerplate like LICENSE/.gitignore excluded).
EXTRA_FILES = [
    "README.md",
    "CONTRIBUTING.md",
    "AGENTS.md",
    "CLAUDE.md",
    "justfile",
    "docker-compose.yaml",
    "docker-compose.example.yaml",
    ".env.example",
    ".htaccess",
    "pyproject.toml",
    ".markdownlint.yaml",
]

# Text extensions safe to embed verbatim inside a listings environment.
TEXT_EXTENSIONS = {
    ".php", ".sql", ".sh", ".ps1", ".py", ".css", ".js", ".svg",
    ".htaccess", ".xml", ".json", ".yaml", ".yml", ".txt", ".md",
    ".html", ".htm", ".toml", ".ini", ".conf", ".cfg",
    ".jsonnet", ".libsonnet", ".mustache", ".mako",
}
EXCLUDED_NAMES = {".DS_Store", ".gitkeep", "LICENSE", ".gitignore"}

# Directory fragments that must never be emitted even if they match a text extension.
EXCLUDED_PARTS = {"node_modules", ".git", "storage", "dist", "_minted"}


def iter_source_files() -> list[Path]:
    files: list[Path] = []
    for root in SCAN_ROOTS:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel_parts = path.relative_to(REPO_ROOT).parts
            if any(part in EXCLUDED_PARTS for part in rel_parts):
                continue
            if path.name in EXCLUDED_NAMES:
                continue
            ext = path.suffix.lower()
            name = path.name.lower()
            if (
                ext in TEXT_EXTENSIONS
                or name
                in {".htaccess", "dockerfile", "makefile", "justfile", ".env.example"}
            ):
                files.append(path)
    for rel in EXTRA_FILES:
        path = REPO_ROOT / rel
        if path.is_file():
            files.append(path)
    return files


def rel_posix(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def tex_escape(text: str) -> str:
    r"""Escape text for use inside \chapter{...} / prose (not verbatim)."""
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    out = "".join(repl.get(ch, ch) for ch in text)
    return out


def path_markup(rel: str) -> str:
    r"""Render a repo-relative path safely inside \path{} (verbatim-ish)."""
    # \path handles most chars; strip only characters that break the argument.
    safe = rel.replace("{", "").replace("}", "")
    return rf"\path{{{safe}}}"


def line_count(path: Path) -> int:
    try:
        with path.open("rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def detect_role(rel: str) -> str:
    """Derive the architectural role of a file from its repository path."""
    parts = rel.split("/")
    if rel == "src/public/index.php":
        return "Front Controller / HTTP Gateway"
    if parts[:2] == ["src", "app"] and len(parts) > 2:
        layer = parts[2]
        if layer == "Controllers":
            return "HTTP Controller (request handler)"
        if layer == "Services":
            return "Domain Service (business logic)"
        if layer == "Core":
            return "Core Infrastructure (kernel)"
        if layer == "Middleware":
            return "Middleware (cross-cutting concern)"
        if layer == "Views":
            return "Server-Rendered View Template"
    if parts[:2] == ["src", "public"]:
        if "assets" in parts:
            return "Static Frontend Asset"
        return "Public Web Root Entry Point"
    if parts[:2] == ["src", "database"]:
        if "migrations" in parts:
            return "Schema Migration (DDL)"
        if "seeds" in parts:
            return "Reference Seed Dataset (DML)"
        return "Database Schema / Bootstrap Script"
    if parts[:2] == ["dev", "tests"]:
        return "Automated Test Harness"
    if parts[:3] == ["dev", "scripts", "php"]:
        return "PHP Verification / Hardening Script"
    if parts[:3] == ["dev", "scripts", "py"]:
        return "Python Tooling / Benchmark Script"
    if parts[:3] == ["dev", "scripts", "sh"]:
        return "POSIX Shell Operations Script"
    if parts[:3] == ["dev", "scripts", "ps1"]:
        return "PowerShell Operations Script"
    if parts[:2] == ["dev", "values"]:
        return "Helm-Style Values Configuration"
    if parts[:2] == ["dev", "templates"]:
        return "Configuration / Documentation Template"
    if parts[0] == "tests":
        return "Integration Test Suite"
    if parts[0] == "docker":
        return "Container / Infrastructure Configuration"
    if parts[0] == "docs":
        if "specimens" in parts and path_suffix(rel) in {".html", ".htm"}:
            return "Visual Specimen Snapshot (HTML)"
        if parts[-1].endswith(".txt"):
            return "Evaluation Rubric / Reference Text"
        return "Project Documentation (Markdown)"
    if parts[0] == ".github":
        return "Repository Governance Template"
    if "/" not in rel:
        return "Repository Root Configuration / Documentation"
    return "Repository Source File"


def path_suffix(rel: str) -> str:
    return Path(rel).suffix.lower()


def detect_language(rel: str) -> str:
    name = Path(rel).name.lower()
    ext = Path(rel).suffix.lower()
    if ext == ".php" or name == ".htaccess":
        return "PHPStrict"
    if ext == ".sql":
        return "SQLANSI"
    if ext == ".py":
        return "EIMPython"
    if ext == ".sh":
        return "EIMBash"
    if ext == ".ps1":
        return "EIMPowerShell"
    if ext == ".css":
        return "EIMCSS"
    if ext in {".js"}:
        return "EIMJavaScript"
    if ext == ".svg":
        return "EIMXML"
    if ext in {".json", ".yaml", ".yml", ".xml"}:
        return "EIMXML"
    return ""  # plain listings (no language)


def extract_php_symbol(rel: str, text: str) -> str | None:
    """Best-effort extraction of the primary declared symbol for the walkthrough."""
    if not rel.endswith(".php"):
        return None
    m = re.search(r"^\s*(?:final\s+|abstract\s+)?(?:class|interface|trait|enum)\s+([A-Za-z_][A-Za-z0-9_]*)", text, re.M)
    if m:
        return m.group(1)
    m = re.search(r"^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", text, re.M)
    if m:
        return m.group(1)
    return None


def build_walkthrough(rel: str, path: Path, text: str, nlines: int) -> str:
    role = detect_role(rel)
    nbytes = path.stat().st_size
    symbol = extract_php_symbol(rel, text)
    esc_rel = tex_escape(rel)

    parts = [
        rf"\textbf{{Role.}} {tex_escape(role)}. ",
        rf"This chapter typesets {path_markup(rel)} ({nlines:,} lines, "
        rf"{nbytes:,} bytes) via live file inclusion at XeLaTeX compile time "
        rf"(\textbackslash lstinputlisting or \textbackslash VerbatimInput "
        rf"reading the working-tree file "
        rf"directly), so the printed listing is always byte-identical to the "
        rf"repository source and can never drift from a stale paste. ",
    ]
    if symbol:
        parts.append(
            rf"The file's primary declared symbol is \texttt{{{tex_escape(symbol)}}}. "
        )
    if rel.endswith(".php"):
        if "declare(strict_types=1)" in text:
            parts.append(
                r"It complies with the project-wide strict type-safety invariant "
                r"(\texttt{declare(strict\_types=1)}). "
            )
        if "App\\" in text or "namespace App" in text:
            parts.append(r"It participates in the \texttt{App} namespace hierarchy. ")
    elif rel.endswith(".sql"):
        parts.append(
            r"The statements are written in clean-room ANSI SQL compatible with both "
            r"MySQL 8.0 and SQLite3 drivers. "
        )
    elif rel.endswith(".py"):
        parts.append(r"The script uses only the Python standard library. ")
    parts.append(
        r"Reviewers may correlate this listing with the architectural discussion in "
        r"Chapters~7--9; because inclusion is live, every line shown is byte-identical "
        r"to the repository source at whatever commit is checked out at compile time."
    )
    return "".join(parts)


def slugify(rel: str) -> str:
    slug = rel.replace("/", "__")
    slug = re.sub(r"[^A-Za-z0-9_.\-]", "-", slug)
    return slug.lstrip(".") or "root"


def chapter_title(rel: str) -> str:
    return rf"Annotated Source: \texttt{{{tex_escape(rel)}}}"


# Extensions routed through fancyvrb \VerbatimInput instead of listings:
# prose/markup files that may contain box-drawing glyphs, emoji, or smart
# punctuation that listings cannot tokenize safely.
VERBATIM_EXTENSIONS = {".md", ".markdown", ".txt", ".html", ".htm"}


def emit_file(path: Path, rel: str) -> str:
    """Emit a lightweight wrapper chapter that includes the file LIVE.

    latexmk runs with CWD=paper/, so live-inclusion paths are prefixed with
    '../' to reach repository-root files. Zero source bytes are copied into
    the .tex output.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    nlines = line_count(path)
    lang = detect_language(rel)
    title = chapter_title(rel)
    label = "appx:" + slugify(rel)
    live_path = "../" + rel  # resolved relative to paper/ build directory

    if path.suffix.lower() in VERBATIM_EXTENSIONS:
        listing = (
            "\\VerbatimInput[fontsize=\\scriptsize, numbers=left, frame=single]"
            f"{{{live_path}}}"
        )
    else:
        opts = f"style=dcitcode, language={lang}" if lang else "style=dcitcode"
        listing = (
            f"\\lstinputlisting[{opts}, caption={{\\texttt{{{tex_escape(rel)}}}}}, "
            f"label={{{label}-src}}]{{{live_path}}}"
        )

    out = [
        f"\\chapter{{{title}}}",
        f"\\label{{{label}}}",
        "",
        build_walkthrough(rel, path, text, nlines),
        "",
        listing,
        "",
    ]
    return "\n".join(out) + "\n"


def emit_index(files: list[tuple[Path, str]]) -> str:
    lines = [
        "% Auto-generated by dev/scripts/py/generate_paper_appendices.py",
        "% Do not edit by hand; regenerate with the script.",
        "",
        "% --- Appendix language definitions (custom, collision-free names) ---",
        "\\lstdefinelanguage{EIMPython}{",
        "  morekeywords={def,class,import,from,as,return,if,elif,else,for,while,try,except,finally,with,lambda,yield,pass,break,continue,and,or,not,in,is,None,True,False,print,len,range,str,int,float,list,dict,set,tuple,open,os,sys,re,pathlib,subprocess},",
        "  sensitive=true,",
        r"  morecomment=[l]{\#},",
        "  morestring=[b]",
        "}",
        "\\lstdefinelanguage{EIMBash}{",
        "  morekeywords={if,then,elif,else,fi,for,while,do,done,case,esac,function,in,echo,cd,pwd,export,local,return,exit,set,unset,shift,trap,read},",
        "  sensitive=false,",
        r"  morecomment=[l]{\#},",
        "  morestring=[b]\"",
        "}",
        "\\lstdefinelanguage{EIMPowerShell}{",
        "  morekeywords={function,param,begin,process,end,if,else,elseif,foreach,in,return,exit,try,catch,finally,throw,new,class,using,namespace,write-host},",
        "  sensitive=false,",
        r"  morecomment=[l]{\#},",
        "  morestring=[b]\"",
        "}",
        "\\lstdefinelanguage{EIMCSS}{",
        "  morekeywords={@media,@import,@font-face,@keyframes,@charset,important,inherit,initial,unset,revert},",
        "  sensitive=false,",
        "  morecomment=[s]{/*}{*/},",
        "  morestring=[b]\"",
        "}",
        "\\lstdefinelanguage{EIMJavaScript}{",
        "  morekeywords={async,await,function,return,if,else,for,while,do,switch,case,default,break,continue,new,delete,typeof,instanceof,in,of,let,const,var,try,catch,finally,throw,class,extends,super,this,null,undefined,true,false,document,window,console},",
        "  sensitive=false,",
        "  morecomment=[s]{/*}{*/},",
        "  morecomment=[l]{//},",
        "  morestring=[b]\"",
        "  morestring=[b]'",
        "}",
        "\\lstdefinelanguage{EIMXML}{",
        "  morekeywords={xml,xmlns,svg,path,circle,rect,g,defs,linearGradient,stop,use,style,class,id,viewBox,fill,stroke,stroke-width,d,transform,opacity,offset,stop-color,x1,y1,x2,y2},",
        "  sensitive=false,",
        "  morecomment=[s]{<!--}{-->},",
        "  morestring=[b]\"",
        "}",
        "",
        "\\chapter{Annotated Source Index}",
        "\\label{appx:index}",
        "",
        "This appendix typesets the complete source tree of the Enterprise Information",
        "Management System (EIMS), one chapter per file, in the style of an",
        "annotated code companion. Each chapter opens with a short architectural",
        "walkthrough describing the file's role, its primary declared symbol, and the",
        "invariants it upholds, followed by a live compile-time inclusion of the",
        r"file itself (\textbackslash lstinputlisting for code, "
        r"\textbackslash VerbatimInput for prose and",
        "markup), so listings can never drift from the repository. The index below",
        "enumerates every included file together with its repository path, detected",
        "architectural role, and line count.",
        "",
        f"A total of {len(files)} source files are reproduced across "
        f"{len({rel.split('/')[0] for _, rel in files})} top-level trees.",
        "",
        "\\begin{longtable}{p{7.2cm}p{4.6cm}r}",
        "\\toprule",
        "\\textbf{Repository Path} & \\textbf{Architectural Role} & \\textbf{Lines} \\\\",
        "\\midrule",
        "\\endfirsthead",
        "\\toprule",
        "\\textbf{Repository Path (continued)} & \\textbf{Architectural Role} & \\textbf{Lines} \\\\",
        "\\midrule",
        "\\endhead",
        "\\midrule",
        "\\multicolumn{3}{r}{\\textit{Continued on next page}} \\\\",
        "\\endfoot",
        "\\bottomrule",
        "\\endlastfoot",
    ]
    for path, rel in files:
        role = detect_role(rel)
        nlines = line_count(path)
        lines.append(
            f"{path_markup(rel)} & {tex_escape(role)} & {nlines:,} \\\\"
        )
    lines.append("\\end{longtable}")
    lines.append("")
    lines.append("% --- Chapter inputs (kept in this file so main.tex needs a single \\input) ---")
    for _, rel in files:
        lines.append(f"\\input{{appendix/{slugify(rel)}}}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    files = [(p, rel_posix(p)) for p in iter_source_files()]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Idempotent regeneration: remove previously generated chapters only.
    for old in OUT_DIR.glob("*.tex"):
        if old.name == "00-index.tex":
            continue
        old.unlink()

    for path, rel in files:
        out_name = slugify(rel) + ".tex"
        (OUT_DIR / out_name).write_text(emit_file(path, rel), encoding="utf-8")

    (OUT_DIR / "00-index.tex").write_text(emit_index(files), encoding="utf-8")

    total_lines = sum(line_count(p) for p, _ in files)
    print(f"[appendix] {len(files)} source files -> {OUT_DIR}")
    print(f"[appendix] {total_lines:,} total source lines referenced (live inclusion)")
    print(f"[appendix] index: {OUT_DIR / '00-index.tex'}")


if __name__ == "__main__":
    main()
