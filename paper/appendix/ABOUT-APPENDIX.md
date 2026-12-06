# Paper Appendix — Annotated Source Companion

This directory is generated. Do not edit the `*.tex` files by hand.

- **Generator**: `dev/scripts/py/generate_paper_appendices.py` (Python stdlib only, idempotent).
- **Regenerate**: `python3 dev/scripts/py/generate_paper_appendices.py`
- **Coverage**: every text source file under `src/`, `dev/tests/`, and `dev/scripts/` — one `\chapter` per file with a short architectural walkthrough plus the verbatim listing.
- **Index**: `00-index.tex` defines the auxiliary listing languages, prints the master index table, and `\input`s every generated chapter. `main.tex` therefore needs only a single `\input{appendix/00-index}` inside an `\appendix` block.
- **Build artifacts**: none are written here by hand; LaTeX auxiliary files (`_minted`, `.aux`) stay inside `paper/` per project policy.
