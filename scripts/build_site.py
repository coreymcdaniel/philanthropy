#!/usr/bin/env python3
"""Build the website in docs/ from the Markdown files in this repository.

The site is plain HTML and one stylesheet, with no outside scripts, fonts,
or trackers. Edit the Markdown files, then run this script to refresh docs/.

Usage:
    python3 scripts/build_site.py
"""

import html
import posixpath
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
TOOLS = ROOT / "tools"
REPO_URL = "https://github.com/coreymcdaniel/philanthropy"
SITE_NAME = "Philanthropy"
SITE_URL = "https://coreymcdaniel.github.io/philanthropy/"

LINK_RE = re.compile(r"\[([^\]]+)\]\(\s*<?([^)\s>]+)>?\s*\)")
CODE_RE = re.compile(r"`([^`]+)`")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
UL_RE = re.compile(r"^[-*]\s+(.*)$")
OL_RE = re.compile(r"^\d+\.\s+(.*)$")
TASK_RE = re.compile(r"^\[([ xX])\]\s+(.*)$")


def source_pages():
    """Return [(source path, output path, nav key)] for every page on the site."""
    pages = [
        (ROOT / "README.md", "index.html", "home"),
        (ROOT / "directory" / "README.md", "directory/index.html", "directory"),
        (ROOT / "CONTRIBUTING.md", "contributing.html", "contributing"),
    ]
    for guide in sorted((ROOT / "guides").glob("*.md")):
        pages.append((guide, f"guides/{guide.stem}.html", "guides"))
    return pages


def tool_pages():
    """Return [(source path, output path)] for the hand-written tool pages."""
    if not TOOLS.exists():
        return []
    pages = []
    for page in sorted(TOOLS.glob("*.html")):
        pages.append((page, f"tools/{page.name}"))
    # Keep the tools overview first.
    pages.sort(key=lambda item: (item[1] != "tools/index.html", item[1]))
    return pages


def slugify(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "").replace("*", "").strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


class Builder:
    def __init__(self):
        self.pages = source_pages()
        self.outputs = {
            src.relative_to(ROOT).as_posix(): out for src, out, _ in self.pages
        }
        self.tools = tool_pages()
        for src, out in self.tools:
            self.outputs[src.relative_to(ROOT).as_posix()] = out
        self.outputs["LICENSE"] = REPO_URL + "/blob/main/LICENSE"

    def rewrite_href(self, href, source, output):
        if re.match(r"^[a-z]+:", href) or href.startswith("#"):
            return href
        path, _, anchor = href.partition("#")
        source_dir = posixpath.dirname(source.relative_to(ROOT).as_posix())
        target = posixpath.normpath(posixpath.join(source_dir, path))
        mapped = self.outputs.get(target)
        if mapped is None:
            mapped = REPO_URL + "/blob/main/" + target
        if not mapped.startswith("http"):
            here = posixpath.dirname(output) or "."
            mapped = posixpath.relpath(mapped, here)
            if mapped.endswith("index.html"):
                mapped = mapped[: -len("index.html")] or "./"
        return mapped + ("#" + anchor if anchor else "")

    def inline(self, text, source, output):
        placeholders = []

        def keep(fragment):
            placeholders.append(fragment)
            return f"\x00{len(placeholders) - 1}\x00"

        def code(match):
            return keep("<code>" + html.escape(match.group(1)) + "</code>")

        def link(match):
            label = self.inline_basic(match.group(1))
            href = self.rewrite_href(match.group(2), source, output)
            external = href.startswith("http")
            attrs = ' rel="noopener"' if external else ""
            return keep(f'<a href="{html.escape(href, quote=True)}"{attrs}>{label}</a>')

        text = CODE_RE.sub(code, text)
        text = LINK_RE.sub(link, text)
        text = html.escape(text, quote=False)
        text = BOLD_RE.sub(r"<strong>\1</strong>", text)
        for index, fragment in enumerate(placeholders):
            text = text.replace(f"\x00{index}\x00", fragment)
        return text

    def inline_basic(self, text):
        text = html.escape(text, quote=False)
        return BOLD_RE.sub(r"<strong>\1</strong>", text)

    def render(self, markdown, source, output):
        lines = markdown.splitlines()
        out = []
        headings = []
        used_ids = {}
        i = 0
        paragraph = []

        def flush():
            if paragraph:
                out.append("<p>" + self.inline(" ".join(paragraph), source, output) + "</p>")
                paragraph.clear()

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not stripped:
                flush()
                i += 1
                continue
            if stripped.startswith("```"):
                flush()
                block = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    block.append(lines[i])
                    i += 1
                out.append("<pre><code>" + html.escape("\n".join(block)) + "</code></pre>")
                i += 1
                continue
            heading = HEADING_RE.match(stripped)
            if heading:
                flush()
                level = len(heading.group(1))
                text = heading.group(2)
                base = slugify(text) or "section"
                count = used_ids.get(base, 0)
                used_ids[base] = count + 1
                anchor = base if count == 0 else f"{base}-{count}"
                headings.append((level, text, anchor))
                out.append(
                    f'<h{level} id="{anchor}">{self.inline(text, source, output)}</h{level}>'
                )
                i += 1
                continue
            if UL_RE.match(stripped) or OL_RE.match(stripped):
                flush()
                ordered = bool(OL_RE.match(stripped))
                pattern = OL_RE if ordered else UL_RE
                items = []
                tasks = False
                while i < len(lines) and pattern.match(lines[i].strip()):
                    item = pattern.match(lines[i].strip()).group(1)
                    task = TASK_RE.match(item)
                    if task and not ordered:
                        tasks = True
                        checked = " checked" if task.group(1).lower() == "x" else ""
                        items.append(
                            f'<li class="task"><label><input type="checkbox" disabled{checked}> '
                            + self.inline(task.group(2), source, output)
                            + "</label>"
                            + "</li>"
                        )
                    else:
                        items.append("<li>" + self.inline(item, source, output) + "</li>")
                    i += 1
                tag = "ol" if ordered else "ul"
                cls = ' class="checklist"' if tasks else ""
                out.append(f"<{tag}{cls}>\n" + "\n".join(items) + f"\n</{tag}>")
                continue
            paragraph.append(stripped)
            i += 1
        flush()
        return "\n".join(out), headings

    def relative(self, output, target):
        here = posixpath.dirname(output) or "."
        rel = posixpath.relpath(target, here)
        if rel.endswith("index.html"):
            rel = rel[: -len("index.html")] or "./"
        return rel

    @staticmethod
    def public_path(output):
        """Return the path visitors use, without index.html at the end."""
        if output == "index.html":
            return ""
        if output.endswith("/index.html"):
            return output[: -len("index.html")]
        return output

    def other_guides(self, output):
        """List the other guides at the end of a guide page."""
        items = []
        for source, out, key in self.pages:
            if key != "guides" or out == output:
                continue
            title = ""
            for line in source.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            href = posixpath.basename(out)
            items.append(
                f'<li><a href="{html.escape(href, quote=True)}">{html.escape(title)}</a></li>'
            )
        return (
            '<nav class="more-guides" aria-labelledby="more-guides">\n'
            '<h2 id="more-guides">More guides</h2>\n<ul>\n'
            + "\n".join(items)
            + "\n</ul>\n</nav>"
        )

    def layout(self, title, body, output, nav_key, description):
        css = self.relative(output, "style.css")
        home = self.relative(output, "index.html")
        directory = self.relative(output, "directory/index.html")
        contributing = self.relative(output, "contributing.html")

        def nav_link(href, label, key):
            current = ' aria-current="page"' if key == nav_key else ""
            return f'<a href="{href}"{current}>{label}</a>'

        nav = "\n        ".join(
            [
                nav_link(home, "Guides", "home" if nav_key == "home" else ""),
                nav_link(directory, "Directory", "directory"),
                *([nav_link(self.relative(output, "tools/index.html"), "Tools", "tools")] if self.tools else []),
                nav_link(contributing, "Contribute", "contributing"),
                f'<a href="{REPO_URL}" rel="noopener">GitHub</a>',
            ]
        )
        if nav_key == "guides":
            nav = nav.replace(f'<a href="{home}">Guides</a>', f'<a href="{home}" aria-current="true">Guides</a>')
        full_title = SITE_NAME if output == "index.html" else f"{title} · {SITE_NAME}"
        # The not-found page can be served for an address at any depth, so its
        # stylesheet and navigation use full addresses.
        if output == "404.html":
            base = "https://coreymcdaniel.github.io/philanthropy/"
            css, home, directory, contributing = (
                base + "style.css", base, base + "directory/", base + "contributing.html"
            )
            nav = "\n        ".join(
                [
                    nav_link(home, "Guides", ""),
                    nav_link(directory, "Directory", ""),
                    nav_link(contributing, "Contribute", ""),
                    f'<a href="{REPO_URL}" rel="noopener">GitHub</a>',
                ]
            )
        canonical = (
            ""
            if output == "404.html"
            else f'\n  <link rel="canonical" href="{SITE_URL}{self.public_path(output)}">'
        )
        robots = '\n  <meta name="robots" content="noindex">' if output == "404.html" else ""
        return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(full_title)}</title>
  <meta name="description" content="{html.escape(description, quote=True)}">{robots}
  <link rel="stylesheet" href="{css}">{canonical}
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{home}">{SITE_NAME}</a>
      <nav aria-label="Site">
        {nav}
      </nav>
    </div>
  </header>
  <main id="main" class="wrap">
{body}
  </main>
  <footer class="site-footer">
    <div class="wrap">
      <p>Notes and resources for giving thoughtfully and supporting nonprofits well. Shared under <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a>. <a href="{REPO_URL}" rel="noopener">Source on GitHub</a>.</p>
    </div>
  </footer>
</body>
</html>
"""

    def write_tool(self, source, output):
        """Wrap a hand-written tool page in the site layout.

        Each file in tools/ holds only the page content. An optional first
        element sets the page title and description:
            <div class="tool-meta" hidden data-title="..." data-description="..."></div>
        It is removed from the published page.
        """
        text = source.read_text(encoding="utf-8")
        title = source.stem.replace("-", " ").capitalize()
        description = ""
        meta = re.match(
            r'\s*<div class="tool-meta" hidden data-title="([^"]*)"'
            r'(?: data-description="([^"]*)")?\s*></div>\s*',
            text,
        )
        if meta:
            title = html.unescape(meta.group(1)) or title
            description = html.unescape(meta.group(2) or "")
            text = text[meta.end():]
        body = text.rstrip() + "\n"
        target = DOCS / output
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            self.layout(title, indent(body), output, "tools", description or title),
            encoding="utf-8",
        )
        print(f"wrote docs/{output}")

    def build(self):
        if DOCS.exists():
            for child in DOCS.iterdir():
                if child.name in ("style.css", ".nojekyll", "CNAME"):
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
        DOCS.mkdir(exist_ok=True)
        (DOCS / ".nojekyll").write_text("", encoding="utf-8")

        for source, output, nav_key in self.pages:
            markdown = source.read_text(encoding="utf-8")
            body, headings = self.render(markdown, source, output)
            title = next((text for level, text, _ in headings if level == 1), SITE_NAME)
            title = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title)
            description = first_paragraph(markdown)
            if output == "directory/index.html":
                body = add_section_cards(body)
            if nav_key == "guides":
                body += "\n" + self.other_guides(output)
            target = DOCS / output
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                self.layout(title, indent(body), output, nav_key, description),
                encoding="utf-8",
            )
            print(f"wrote docs/{output}")

        for source, output in self.tools:
            self.write_tool(source, output)

        not_found = """<h1>Page not found</h1>
<p>Sorry, there is no page at this address. It may have moved, or the link may have a typo.</p>
<ul>
<li><a href="https://coreymcdaniel.github.io/philanthropy/">Guides and notes</a></li>
<li><a href="https://coreymcdaniel.github.io/philanthropy/directory/">Resource directory</a></li>
<li><a href="https://coreymcdaniel.github.io/philanthropy/tools/">Tools</a></li>
<li><a href="https://coreymcdaniel.github.io/philanthropy/contributing.html">How to contribute</a></li>
</ul>
<p>If you followed a link from this site that no longer works, please <a href="https://github.com/coreymcdaniel/philanthropy/issues" rel="noopener">open an issue on GitHub</a> so it can be fixed.</p>"""
        (DOCS / "404.html").write_text(
            self.layout(
                "Page not found",
                indent(not_found),
                "404.html",
                "not-found",
                "The page you were looking for could not be found on the Philanthropy notes site.",
            ),
            encoding="utf-8",
        )
        print("wrote docs/404.html")

        locations = [SITE_URL + self.public_path(out) for _, out, _ in self.pages]
        locations += [SITE_URL + self.public_path(out) for _, out in self.tools]
        sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        sitemap += [f"  <url><loc>{html.escape(loc)}</loc></url>" for loc in locations]
        sitemap.append("</urlset>")
        (DOCS / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
        print("wrote docs/sitemap.xml")
        (DOCS / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8"
        )
        print("wrote docs/robots.txt")


def first_paragraph(markdown):
    for block in re.split(r"\n\s*\n", markdown):
        block = block.strip()
        if block and not block.startswith("#") and not block.startswith("-"):
            text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", block)
            text = text.replace("**", "").replace("\n", " ")
            if len(text) <= 200:
                return text
            # Cut at the end of a sentence when one fits, otherwise at a word.
            cut = text[:200]
            sentence_end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
            if sentence_end >= 80:
                return cut[: sentence_end + 1]
            words = cut[: cut.rfind(" ")].rstrip(",;:").split(" ")
            while len(words) > 1 and words[-1].lower() in {
                "and", "or", "the", "a", "an", "of", "to", "for", "in", "on", "with", "by",
            }:
                words.pop()
            return " ".join(words).rstrip(",;:") + "..."
    return "Notes and resources for giving thoughtfully and supporting nonprofits well."


def add_section_cards(body):
    """Mark directory sections so the stylesheet can present them as cards."""
    return body.replace("<h2 ", '<h2 class="section" ')


def indent(body):
    return "\n".join("    " + line if line else line for line in body.splitlines())


if __name__ == "__main__":
    Builder().build()
