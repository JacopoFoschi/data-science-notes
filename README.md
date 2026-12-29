# Data Science Notes

Markdown study notes, rendered to a static site with [Zensical](https://zensical.org)
and published on GitHub Pages.

## Usage

```bash
uv sync                    # install Zensical into .venv
uv run zensical serve      # live preview at http://localhost:8000
uv run zensical build      # build the static site into site/
```

Pushing to `main` builds and deploys the site via `.github/workflows/docs.yml`
(repo Settings → Pages → Source: **GitHub Actions**).

## Layout

```
docs/
├── index.md            # landing page
├── bibliography.md     # all references
└── <topic>/            # one folder per topic (kebab-case)
    ├── <note>.md
    ├── img/            # images used by the topic's notes
    └── code/           # runnable scripts (embed with --8<-- snippets)
```

## Adding a note

1. Create `docs/<topic>/<note-name>.md`, with images in `docs/<topic>/img/`
   and image links written relative to the note: `![alt](img/figure.png)`.
2. Add it to `nav` in `zensical.toml` and link it from `docs/index.md`.
3. Cite its sources (see below).

## Citations

References live in one BibTeX file, `docs/references.bib` (export entries from
Zotero, Google Scholar, arXiv, …). In a note, cite with `[@key]` or `[@key1; @key2]`:

```markdown
Granger and Newbold showed this in 1974 [@granger1974].
```

- Each citation renders as a numbered link, and the page gets a **References** section listing the sources it cites.
- `docs/bibliography.md` contains a `\bibliography` line, which is replaced at build time by every
  entry, grouped into Books / Courses / Papers / Articles & blogs (taken from the entry type;
  override with a `group = {Courses}` field), with links back to the citing pages.
- An unknown key fails the build.
- Don't put a literal at-sign in `.bib` comments: pybtex reads it as the start of an entry.
- During `zensical serve`, the bibliography's "Cited in" links refresh only after restarting
  the server. `zensical build` and CI always regenerate them.

The extension is the local package `src/notes_cite/`, enabled in `zensical.toml`.

Syntax available: admonitions (`!!! note`, `!!! tip "Title"`), math (`$...$`, `$$...$$`),
code blocks, tabs, footnotes, mermaid diagrams, and snippets (`--8<-- "topic/code/file.py"`).
