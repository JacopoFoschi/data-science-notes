"""BibTeX citations for Zensical / Python-Markdown.

Syntax (pandoc style):

    ... as shown in [@granger1974].
    ... see [@granger1974; @stanford_cme295_2025].

Every page that cites something gets a numbered "References" section at the end.
A line containing only ``\\bibliography`` is replaced by the full bibliography,
grouped by type, with links back to the pages that cite each entry.

Unknown citation keys abort the build.

Configuration in zensical.toml:

    [project.markdown_extensions]
    notes_cite.bibfile = "docs/references.bib"
    notes_cite.docs_dir = "docs"
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor
from pybtex.database import Entry, parse_file
from pybtex.richtext import Text

# [@key] or [@key1; @key2]
CITE_RE = re.compile(r"\[@([\w:.\-]+(?:\s*;\s*@[\w:.\-]+)*)\]")
# inline code spans are matched first so citations inside them are left alone
CODE_OR_CITE_RE = re.compile(r"(`+)(?:.+?)\1|" + CITE_RE.pattern)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
BIBLIOGRAPHY_MARKER = "\\bibliography"

# Bibliography section for each BibTeX entry type; override with `group = {...}`
GROUPS = {
    "book": "Books",
    "incollection": "Books",
    "inbook": "Books",
    "article": "Papers",
    "inproceedings": "Papers",
    "conference": "Papers",
    "techreport": "Papers",
    "phdthesis": "Papers",
    "mastersthesis": "Papers",
    "unpublished": "Papers",
    "online": "Articles & blogs",
    "misc": "Articles & blogs",
}
GROUP_ORDER = ["Books", "Courses", "Papers", "Articles & blogs"]


class CitationError(Exception):
    pass


# --------------------------------------------------------------------------- #
# Formatting
# --------------------------------------------------------------------------- #
def _latex(value: str) -> str:
    """Convert a BibTeX/LaTeX field value to plain text."""
    return Text.from_latex(value).render_as("text").strip()


def _md_escape(text: str) -> str:
    return re.sub(r"([\\`*_\[\]<>#|])", r"\\\1", text)


def _person(person) -> str:
    last = _latex(" ".join(person.prelast_names + person.last_names))
    initials = " ".join(
        f"{_latex(n)[0]}." for n in person.first_names + person.middle_names if _latex(n)
    )
    return f"{last}, {initials}" if initials else last


def _authors(entry: Entry) -> str:
    people = entry.persons.get("author") or entry.persons.get("editor") or []
    names = [_person(p) for p in people]
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " & " + names[-1]


def format_entry(entry: Entry) -> str:
    """Format one entry as a single line of Markdown."""
    f = {k.lower(): _latex(v) for k, v in entry.fields.items()}
    parts = []
    authors = _authors(entry)
    year = f.get("year") or f.get("date", "")[:4]
    if authors:
        parts.append(f"{_md_escape(authors)} ({year or 'n.d.'}).")
    elif year:
        parts.append(f"({year}).")
    if "title" in f:
        parts.append(f"*{_md_escape(f['title'])}*.")

    venue = f.get("journal") or f.get("booktitle")
    if venue:
        v = _md_escape(venue)
        if "volume" in f:
            v += f", {f['volume']}"
            if "number" in f:
                v += f"({f['number']})"
        if "pages" in f:
            v += f", {f['pages'].replace('--', '–')}"
        parts.append(v + ".")
    for key in ("howpublished", "publisher", "institution", "school"):
        if key in f:
            parts.append(_md_escape(f[key]) + ".")

    link = f.get("url") or (f"https://doi.org/{f['doi']}" if "doi" in f else None)
    if link:
        parts.append(f"[Link]({link})")
    return " ".join(parts)


# --------------------------------------------------------------------------- #
# Data loading
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=None)
def _load_bib(path: str, mtime: float):
    return parse_file(path, bib_format="bibtex").entries


def _keys_in(text: str) -> list[str]:
    """Citation keys in order of first appearance, ignoring fenced and inline code."""
    keys: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for m in CODE_OR_CITE_RE.finditer(line):
            if m.group(2):
                for k in re.split(r"\s*;\s*", m.group(2)):
                    k = k.lstrip("@")
                    if k not in keys:
                        keys.append(k)
    return keys


def _page_title(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem.replace("-", " ").capitalize()


# --------------------------------------------------------------------------- #
# Markdown processing
# --------------------------------------------------------------------------- #
class CitePreprocessor(Preprocessor):
    def __init__(self, md, config):
        super().__init__(md)
        self.bibfile = Path(config["bibfile"])
        self.docs_dir = Path(config["docs_dir"])

    @property
    def entries(self):
        if not self.bibfile.exists():
            raise CitationError(f"notes_cite: bibliography file not found: {self.bibfile}")
        return _load_bib(str(self.bibfile), self.bibfile.stat().st_mtime)

    def _check(self, keys, where="page"):
        missing = [k for k in keys if k not in self.entries]
        if missing:
            raise CitationError(
                f"notes_cite: unknown citation key(s) in {where}: {', '.join(missing)} "
                f"(not in {self.bibfile})"
            )

    def run(self, lines):
        text = "\n".join(lines)
        has_bib = any(l.strip() == BIBLIOGRAPHY_MARKER for l in lines)
        keys = _keys_in(text)
        if not keys and not has_bib:
            return lines
        self._check(keys)
        numbers = {k: i for i, k in enumerate(keys, start=1)}

        out: list[str] = []
        in_fence = False
        for line in lines:
            if FENCE_RE.match(line):
                in_fence = not in_fence
            if in_fence or FENCE_RE.match(line):
                out.append(line)
            elif line.strip() == BIBLIOGRAPHY_MARKER:
                out.extend(self._bibliography())
            else:
                out.append(CODE_OR_CITE_RE.sub(lambda m: self._cite(m, numbers), line))

        if keys:
            out += ["", "## References", ""]
            for k in keys:
                out.append(f'{numbers[k]}. <span id="ref-{k}"></span>{format_entry(self.entries[k])}')
            out.append("")
        return out

    @staticmethod
    def _cite(m, numbers):
        if not m.group(2):  # inline code: leave untouched
            return m.group(0)
        ks = [k.lstrip("@") for k in re.split(r"\s*;\s*", m.group(2))]
        return "\\[" + ", ".join(f"[{numbers[k]}](#ref-{k})" for k in ks) + "\\]"

    def _bibliography(self) -> list[str]:
        """Full bibliography, grouped, with backlinks (links relative to docs root)."""
        cited_by: dict[str, list[tuple[str, str]]] = {}
        for page in sorted(self.docs_dir.rglob("*.md")):
            text = page.read_text(encoding="utf-8")
            page_keys = _keys_in(text)
            if not page_keys:
                continue
            rel = page.relative_to(self.docs_dir).as_posix()
            self._check(page_keys, where=rel)
            for k in page_keys:
                cited_by.setdefault(k, []).append((_page_title(page), rel))

        groups: dict[str, list[tuple[str, str]]] = {}
        for key, entry in self.entries.items():
            group = _latex(entry.fields.get("group", "")) or GROUPS.get(entry.type.lower(), "Other")
            groups.setdefault(group, []).append((key, entry))

        order = GROUP_ORDER + sorted(g for g in groups if g not in GROUP_ORDER)
        out: list[str] = []
        for group in order:
            if group not in groups:
                continue
            out += ["", f"## {group}", ""]
            items = sorted(groups[group], key=lambda ke: (_authors(ke[1]), ke[1].fields.get("year", "")))
            for key, entry in items:
                line = f"- {format_entry(entry)}"
                if key in cited_by:
                    refs = ", ".join(f"[{t}]({p}#ref-{key})" for t, p in cited_by[key])
                    line += f"  \n  *Cited in: {refs}*"
                out.append(line)
        out.append("")
        return out


class CiteExtension(Extension):
    def __init__(self, **kwargs):
        self.config = {
            "bibfile": ["docs/references.bib", "Path to the BibTeX file"],
            "docs_dir": ["docs", "Docs directory, scanned for the bibliography backlinks"],
        }
        super().__init__(**kwargs)

    def extendMarkdown(self, md):
        # after snippets (32) so included files are processed, before fenced code (25)
        md.preprocessors.register(CitePreprocessor(md, self.getConfigs()), "notes_cite", 30)


def makeExtension(**kwargs):
    return CiteExtension(**kwargs)
