"""docs-site: the documentation site, built from docs/ with Zensical.

    docs-site build [DIR]   build the site strictly into DIR (default a temp directory, deleted
                            after) and fail on any warning. DIR is replaced only after the build
                            passed, and only when it is missing, empty or a previous build.

The site is zensical.toml over the pages in docs/, with the theme overrides in overrides/ (its
main.html opens a picture larger on a click). docs/glossary.md takes GLOSSARY.md in, and every
page gets an abbreviation for each of its terms, so a term shows its meaning on hover. The build
copies all of them into a temp directory and
builds there, so nothing in the checkout changes. Before Zensical runs it fails on a page of docs/
that the nav leaves out, and after Zensical on a page that has the browser fetch anything from
another host (a script, stylesheet, font or picture), naming the page, the line and the URL.

A diagram is a fenced code block whose info string starts with a Kroki diagram type and holds the
alt text, as in ```plantuml alt="What it shows". The build sends its source to the Kroki server that
AIM_KROKI_URL names (https://kroki.io when unset) for an SVG, which resvg converts to a PNG at twice
its size on white, so it is sharp on a HiDPI screen and shows in the dark color scheme too. The PNG
goes beside the page, shown at half its width in the block's place. resvg draws the labels with
installed fonts (GENERIC_FONTS stand in for serif, sans-serif and monospace), so a label whose font
no installed font can draw fails the build instead of going missing. Each PNG is cached in
.cache/kroki/ under a hash of its type, source and converter settings, so a later build needs no
server. A server that is busy or cannot be reached gets the request again after each delay of
KROKI_RETRY_DELAYS.

Each mention of an ADR in the prose of a page, as in "ADR 0011", links to its file in dev/adr/ on
GitHub at the ref AIM_DOCS_REF names: main when unset, a pull request's head commit in its
preview. A mention of an ADR that does not exist fails the build.

Zensical writes 404.html with paths from the root, since the server answers it at any depth, so the
build gives those paths the prefix the site is served under: AIM_DOCS_PREFIX, / when unset.
"""

import hashlib
import html
import http.client
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.error
import urllib.request
from collections.abc import Iterator
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import cast, override
from urllib.parse import urlsplit
from xml.etree import ElementTree

import resvg_py
from pydantic import BaseModel, JsonValue

ROOT = Path(__file__).resolve().parent.parent
CONFIG = "zensical.toml"
DOCS = "docs"
OVERRIDES = "overrides"
# docs/glossary.md takes it in as a snippet
GLOSSARY = "GLOSSARY.md"
# the abbreviations the build makes from the glossary, which every page gets appended
# (pymdownx.snippets.auto_append in zensical.toml), so each term shows its meaning on hover
ABBREVIATIONS = ".glossary-abbreviations.md"
# a term of the glossary: its name in bold with a colon, alone on its line, then its meaning
TERM = re.compile(r"^\*\*([^*\n]+)\*\*:\n((?:(?!_Avoid_)[^\n]+\n)+)", re.MULTILINE)
# the file docs-site puts at the top of every site it builds, so only such a directory is replaced
BUILD_MARKER = ".docs-site"
PREFIX_ENV = "AIM_DOCS_PREFIX"
# the git ref that links to ADRs point at: main, or a pull request's head commit in its preview
REF_ENV = "AIM_DOCS_REF"
ADR_DIR = ROOT / "dev" / "adr"
# "ADR 0011" in prose, not already inside a link
ADR_MENTION = re.compile(r"(?<![\[\w/-])ADR (\d{4})\b(?!\])")
# the parts of a line that stay as they are: code spans and links
KEPT = re.compile(r"(`[^`]*`|\[[^\]]*\]\([^)]*\))")
NOT_FOUND_PAGE = "404.html"
# a path from the root as an attribute's value or a value of the theme's config, but not a URL of
# another host (//host/...)
ROOT_PATH = re.compile(r'(="|":")/(?!/)')
VALID_PREFIX = re.compile(r"/(?:[^/\s\"'<>?#]+/)*")

# the diagram types of Kroki, by the name its URL takes, as https://kroki.io/ lists them
KROKI_TYPES = frozenset(
    {
        "actdiag",
        "blockdiag",
        "bpmn",
        "bytefield",
        "c4plantuml",
        "d2",
        "dbml",
        "ditaa",
        "erd",
        "excalidraw",
        "goat",
        "graphviz",
        "mermaid",
        "nomnoml",
        "nwdiag",
        "packetdiag",
        "pikchr",
        "plantuml",
        "rackdiag",
        "seqdiag",
        "structurizr",
        "svgbob",
        "symbolator",
        "tikz",
        "umlet",
        "vega",
        "vegalite",
        "wavedrom",
        "wireviz",
    }
)
KROKI_URL = "AIM_KROKI_URL"
KROKI_DEFAULT = "https://kroki.io"
KROKI_TIMEOUT = 60
# the seconds to wait before each new try after a transient error
KROKI_RETRY_DELAYS = (2, 5, 10)
# the statuses of a server that is busy or failed for a moment, not of a diagram it refuses
KROKI_TRANSIENT = frozenset({408, 429, 500, 502, 503, 504})
KROKI_CACHE = ROOT / ".cache" / "kroki"
# Mermaid writes its labels as HTML in foreignObject elements, which resvg leaves out, unless this
# first line has it write SVG text. The seed fixes the shape of rounded ends.
MERMAID_INIT = (
    '%%{init: {"handDrawnSeed": 1, "htmlLabels": false, "flowchart": {"htmlLabels": false}}}%%'
)
MERMAID_HAS_INIT = re.compile(r"\s*%%\{\s*init(?:ialize)?\s*:")
ZOOM = 2
BACKGROUND = "#ffffff"
# the CSS pixel's. resvg's default of 0 makes a size in pt (as Graphviz and PlantUML write them) 0.
DPI = 96
CONVERTER = f"resvg zoom={ZOOM} background={BACKGROUND} dpi={DPI}"
# the installed fonts that may stand in for each generic family, the first one that draws wins.
# resvg's own choices (Times New Roman, Arial, Courier New) are missing on many Linux systems.
GENERIC_FONTS = {
    "serif": ("Times New Roman", "Times", "Liberation Serif", "DejaVu Serif", "Noto Serif"),
    "sans-serif": ("Arial", "Helvetica", "Liberation Sans", "DejaVu Sans", "Noto Sans"),
    "monospace": ("Courier New", "Liberation Mono", "DejaVu Sans Mono", "Noto Sans Mono"),
}
# named fonts diagrams often ask for, by the generic family that draws them where they are
# missing. resvg draws a missing font in serif, so a list of these alone gets that family added.
NAMED_FONTS = {
    "serif": ("times", "times new roman", "times-roman", "georgia", "cambria", "palatino"),
    "sans-serif": (
        "arial",
        "helvetica",
        "helvetica neue",
        "verdana",
        "tahoma",
        "trebuchet ms",
        "segoe ui",
        "calibri",
        "roboto",
        "open sans",
    ),
    "monospace": ("courier", "courier new", "consolas", "menlo", "monaco", "lucida console"),
}
GENERIC_BY_NAME = {name: generic for generic, names in NAMED_FONTS.items() for name in names}
# a family no system has: a probe with it as serif finds only the family the probe names
NOWHERE = "aim no such font"
PROBE = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20">'
    '<text x="2" y="16" font-size="16" font-family="{family}">{text}</text></svg>'
)
CSS_FAMILY = re.compile(r"font-family\s*:\s*([^;}]+)")
# an @font-face rule declares a font the SVG embeds, which resvg does not load, so it is kept as it
# is and its family is no font a text can draw in
FONT_FACE = re.compile(r"@font-face\s*\{[^}]*\}")
CSS_FONT = re.compile(r"(@font-face\s*\{[^}]*\})|font-family\s*:\s*([^;}]+)")
# d2 embeds its fonts (Source Sans Pro and Source Code Pro) by names like d2-123-font-bold. Its
# boxes are sized for them, so the installed Source Sans 3 (fonts-adobe-sourcesans3) draws its
# text, as DejaVu Sans would overflow them. Without it the text falls back to sans-serif.
D2_FONT = re.compile(r"d2-\d+-font-([a-z-]+)")
# quoted, as a CSS font name that is not quoted cannot start with a digit
D2_SANS = "Source Sans 3"
SVG_NS = "http://www.w3.org/2000/svg"
OPENING_FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})(.*)$")
ALT = re.compile(r'\balt="([^"]*)"')

# a link rel that only points somewhere, which the browser does not fetch
LINK_ONLY = frozenset({"canonical", "alternate", "next", "prev", "author", "license", "me"})
CSS_URL = re.compile(r"(?:url\(|@import)\s*['\"]?([^'\")\s;]+)")


@dataclass(frozen=True)
class Fonts:
    """The installed font resvg draws each generic family in."""

    serif: str
    sans_serif: str
    monospace: str

    def of(self, generic: str) -> str:
        return {"serif": self.serif, "sans-serif": self.sans_serif}.get(generic, self.monospace)


def render(svg: str, fonts: Fonts, serif: str | None = None) -> bytes:
    return resvg_py.svg_to_bytes(
        svg_string=svg,
        font_family=serif or fonts.serif,
        serif_family=serif or fonts.serif,
        sans_serif_family=fonts.sans_serif,
        monospace_family=fonts.monospace,
    )


def draws(family: str, fonts: Fonts, serif: str) -> bool:
    """Whether resvg draws text in family, with serif as the fallback for a missing font."""
    try:
        text = render(PROBE.format(family=html.escape(family), text="Mg"), fonts, serif)
        empty = render(PROBE.format(family=html.escape(family), text=""), fonts, serif)
    except ValueError:
        return False
    return text != empty


def installed_fonts() -> Fonts:
    nowhere = Fonts(NOWHERE, NOWHERE, NOWHERE)

    def first(generic: str) -> str:
        candidates = GENERIC_FONTS[generic]
        return next((f for f in candidates if draws(f, nowhere, NOWHERE)), NOWHERE)

    return Fonts(first("serif"), first("sans-serif"), first("monospace"))


def d2_font(parts: list[str]) -> tuple[str, dict[str, str]]:
    """The generic family and the CSS that draw an embedded d2 font with an installed one."""
    css: dict[str, str] = {}
    if "bold" in parts:
        css["font-weight"] = "bold"
    elif "semibold" in parts:
        css["font-weight"] = "600"
    if "italic" in parts:
        css["font-style"] = "italic"
    return ("monospace" if "mono" in parts else f"'{D2_SANS}', sans-serif"), css


def fitted(family: str) -> tuple[str, dict[str, str]]:
    """A font-family list as resvg draws it as meant, with any CSS a d2 font asks for besides: a
    generic family in lower case, and one added after a list of named fonts alone, as resvg draws
    a missing font in serif."""
    names = [name.strip() for name in family.split(",") if name.strip()]
    lowered = [name.lower() if name.lower() in GENERIC_FONTS else name for name in names]
    if any(name in GENERIC_FONTS for name in lowered):
        return ", ".join(lowered), {}
    for name in names:
        bare = name.strip("'\"")
        d2 = D2_FONT.fullmatch(bare)
        if d2 is not None:
            generic, css = d2_font(d2[1].split("-"))
            return ", ".join([*names, generic]), css
        generic = GENERIC_BY_NAME.get(bare.lower())
        if generic is not None:
            return ", ".join([*names, generic]), {}
    return family, {}


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def with_generic_families(svg: bytes) -> bytes:
    """The SVG with every font-family list fitted, the same bytes when none needed it."""
    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError:
        return svg
    changed = False

    def fit_css(css: str) -> str:
        def one(match: re.Match[str]) -> str:
            nonlocal changed
            if match[1] is not None:
                return match[0]
            value = match[2].rstrip()
            family, extra = fitted(value)
            if family == value and not extra:
                return match[0]
            changed = True
            declarations = "".join(f"; {name}: {setting}" for name, setting in extra.items())
            return f"font-family: {family}{declarations}{match[2][len(value) :]}"

        return CSS_FONT.sub(one, css)

    for element in root.iter():
        family = element.get("font-family")
        if family is not None:
            new, extra = fitted(family)
            if new != family or extra:
                changed = True
                element.set("font-family", new)
                for name, setting in extra.items():
                    _ = element.attrib.setdefault(name, setting)
        style = element.get("style")
        if style is not None:
            element.set("style", fit_css(style))
        if local(element.tag) == "style" and element.text is not None:
            element.text = fit_css(element.text)
    if not changed:
        return svg
    ElementTree.register_namespace("", SVG_NS)
    return ElementTree.tostring(root)


def text_families(svg: bytes) -> list[str]:
    """The font-family lists of an SVG that holds text, "" for resvg's default, else none."""
    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError:
        return []
    elements = list(root.iter())
    texts = [e for e in elements if local(e.tag) == "text"]
    if not any("".join(text.itertext()).strip() for text in texts):
        return []
    found: list[str] = []
    for element in elements:
        family = element.get("font-family")
        if family is not None:
            found.append(family)
        css = element.get("style") or ""
        if local(element.tag) == "style":
            css += " " + "".join(element.itertext())
        found += CSS_FAMILY.findall(FONT_FACE.sub("", css))
    return list(dict.fromkeys(family.strip() for family in found)) or [""]


def missing_font(svg: bytes, fonts: Fonts) -> str | None:
    """Why a text of the SVG would be left out or drawn in another font, or None."""
    for family in text_families(svg):
        names = [name.strip() for name in family.split(",")]
        generic = (
            "serif" if not family.strip() else next((n for n in names if n in GENERIC_FONTS), None)
        )
        if generic is None:
            if draws(family, fonts, NOWHERE):
                continue
            return (
                f"no installed font draws its text in {family}, and it names no generic family "
                "(serif, sans-serif or monospace) to fall back on"
            )
        if not draws(family, fonts, fonts.of(generic)):
            tried = ", ".join(GENERIC_FONTS[generic])
            return f"no installed font draws its {generic} text, tried {tried}"
    return None


@dataclass(frozen=True)
class Diagram:
    """A fenced code block of a Kroki type. line is the opening fence's, counted from 1, start and
    end the indexes of the block's first and last line."""

    line: int
    start: int
    end: int
    kind: str
    alt: str
    source: str
    indent: str

    def kroki_source(self) -> str:
        if self.kind == "mermaid" and not MERMAID_HAS_INIT.match(self.source):
            return f"{MERMAID_INIT}\n{self.source}"
        return self.source

    def key(self) -> str:
        """The hash a picture is named and cached by: its type, its source and the converter."""
        settings = repr((self.kind, self.kroki_source(), CONVERTER, GENERIC_FONTS, NAMED_FONTS))
        return hashlib.sha256(settings.encode()).hexdigest()


def closes(line: str, fence: str) -> bool:
    stripped = line.strip()
    return len(stripped) >= len(fence) and set(stripped) == {fence[0]}


def diagrams(text: str) -> list[Diagram]:
    """The fenced code blocks of a page whose info string starts with a Kroki type. A block of
    another language is skipped whole, so an example inside it does not count."""
    lines = text.split("\n")
    found: list[Diagram] = []
    index = 0
    while index < len(lines):
        match = OPENING_FENCE.match(lines[index])
        if not match:
            index += 1
            continue
        indent, fence, info = match[1], match[2], match[3]
        end = index + 1
        while end < len(lines) and not closes(lines[end], fence):
            end += 1
        words = info.split(maxsplit=1)
        if words and words[0] in KROKI_TYPES:
            alt = ALT.search(info)
            body = [
                line.removeprefix(indent) if line.startswith(indent) else line.lstrip()
                for line in lines[index + 1 : end]
            ]
            found.append(
                Diagram(
                    line=index + 1,
                    start=index,
                    end=min(end, len(lines) - 1),
                    kind=words[0],
                    alt=alt[1].strip() if alt else "",
                    source="\n".join(body) + "\n",
                    indent=indent,
                )
            )
        index = end + 1
    return found


class KrokiError(Exception):
    def __init__(self, message: str, *, reached: bool, transient: bool) -> None:
        super().__init__(message)
        self.reached: bool = reached
        self.transient: bool = transient


def fetch_svg(diagram: Diagram) -> bytes:
    base = os.environ.get(KROKI_URL, "").strip() or KROKI_DEFAULT
    url = f"{base.rstrip('/')}/{diagram.kind}/svg"
    request = urllib.request.Request(
        url,
        data=diagram.kroki_source().encode(),
        method="POST",
        headers={
            "Content-Type": "text/plain",
            "Accept": "image/svg+xml",
            "User-Agent": "aim-docs-site",
        },
    )
    try:
        response = cast(
            http.client.HTTPResponse, urllib.request.urlopen(request, timeout=KROKI_TIMEOUT)
        )
        with response:
            return response.read()
    except urllib.error.HTTPError as error:
        message = error.read().decode(errors="replace").strip() or str(error.reason)
        raise KrokiError(
            f"{url} answered {error.code}: {message}",
            reached=True,
            transient=error.code in KROKI_TRANSIENT,
        ) from None
    except (OSError, http.client.HTTPException) as error:
        raise KrokiError(
            f"{url} could not be reached: {error}", reached=False, transient=True
        ) from None


def fetch_with_retries(diagram: Diagram, place: str) -> bytes:
    for delay in KROKI_RETRY_DELAYS:
        try:
            return fetch_svg(diagram)
        except KrokiError as error:
            if not error.transient:
                raise
            print(f"docs-site: {place}: {error}, trying again in {delay} s", file=sys.stderr)
            time.sleep(delay)
    try:
        return fetch_svg(diagram)
    except KrokiError as error:
        tries = len(KROKI_RETRY_DELAYS) + 1
        raise KrokiError(
            f"{error} ({tries} tries)", reached=error.reached, transient=error.transient
        ) from None


def convert(svg: bytes, png: Path, fonts: Fonts) -> str | None:
    """Writes the PNG of an SVG, or says why it cannot."""
    source = with_generic_families(svg)
    why = missing_font(source, fonts)
    if why is not None:
        return why
    try:
        data = resvg_py.svg_to_bytes(
            svg_string=source.decode(),
            zoom=ZOOM,
            background=BACKGROUND,
            dpi=DPI,
            font_family=fonts.serif,
            serif_family=fonts.serif,
            sans_serif_family=fonts.sans_serif,
            monospace_family=fonts.monospace,
        )
    except (ValueError, UnicodeDecodeError) as error:
        return f"resvg could not convert the SVG of Kroki, {error}"
    # written beside the cache and renamed, so a failed write leaves nothing
    with tempfile.NamedTemporaryFile(dir=png.parent, suffix=".partial", delete=False) as partial:
        _ = partial.write(data)
    _ = Path(partial.name).replace(png)
    return None


def png_width(path: Path) -> int:
    """The width of a PNG, from its IHDR chunk."""
    width: int = struct.unpack(">I", path.read_bytes()[16:20])[0]
    return width


def picture(diagram: Diagram, name: str, width: int) -> str:
    alt = re.sub(r"([\\\[\]])", r"\\\1", diagram.alt)
    return f'{diagram.indent}![{alt}]({name}){{ width="{width // 2}" }}'


def render_diagrams(docs: Path) -> list[str]:
    """Turn every diagram of the pages under docs into a PNG beside its page, the problems found."""
    pages = {
        page: found for page in sorted(docs.rglob("*.md")) if (found := diagrams(page.read_text()))
    }

    def where(page: Path, diagram: Diagram) -> str:
        return f"{page.relative_to(docs.parent).as_posix()}:{diagram.line}"

    problems = [
        f'{where(page, d)}: diagram without alt text, write alt="WHAT IT SHOWS" after {d.kind}'
        for page, found in pages.items()
        for d in found
        if not d.alt
    ]
    if problems:
        return problems
    KROKI_CACHE.mkdir(parents=True, exist_ok=True)
    fonts: Fonts | None = None
    for page, found in pages.items():
        for d in found:
            png = KROKI_CACHE / f"{d.key()}.png"
            if png.is_file():
                continue
            try:
                svg = fetch_with_retries(d, where(page, d))
            except KrokiError as error:
                problems.append(
                    f"{where(page, d)}: Kroki could not render the {d.kind} diagram, {error}"
                )
                if not error.reached:
                    return problems
                continue
            fonts = fonts or installed_fonts()
            why = convert(svg, png, fonts)
            if why is not None:
                problems.append(f"{where(page, d)}: {why}")
    if problems:
        return problems
    for page, found in pages.items():
        lines = page.read_text().split("\n")
        for d in reversed(found):
            name = f"diagram-{d.key()[:16]}.png"
            _ = shutil.copyfile(KROKI_CACHE / f"{d.key()}.png", page.parent / name)
            lines[d.start : d.end + 1] = [picture(d, name, png_width(page.parent / name))]
        _ = page.write_text("\n".join(lines))
    return []


def css_urls(css: str) -> list[str]:
    return [match[1] for match in CSS_URL.finditer(css)]


def repo_url() -> str:
    config = _ConfigFile.model_validate(tomllib.loads((ROOT / CONFIG).read_text()))
    return config.project.repo_url.rstrip("/")


def link_adrs(docs: Path, ref: str) -> list[str]:
    """Turn each mention of an ADR in the prose of the pages into a link to its file on GitHub at
    ref, the problems found: a mention of an ADR that does not exist."""
    files = {path.name[:4]: path.name for path in ADR_DIR.glob("[0-9][0-9][0-9][0-9]-*.md")}
    base = f"{repo_url()}/blob/{ref}/{ADR_DIR.relative_to(ROOT).as_posix()}"
    problems: list[str] = []
    for page in sorted(docs.rglob("*.md")):
        lines = page.read_text().split("\n")
        fence: str | None = None
        for number, line in enumerate(lines):
            opening = OPENING_FENCE.match(line)
            if fence is not None:
                if closes(line, fence):
                    fence = None
                continue
            if opening is not None:
                fence = str(opening[2])
                continue
            if line.startswith("#"):
                continue
            where = f"{page.relative_to(docs.parent).as_posix()}:{number + 1}"

            def link(match: re.Match[str], where: str = where) -> str:
                adr = str(match[1])
                name = files.get(adr)
                if name is None:
                    problems.append(f"{where}: there is no ADR {adr} in dev/adr/")
                    return match[0]
                return f"[{match[0]}]({base}/{name})"

            parts = KEPT.split(line)
            parts[::2] = [ADR_MENTION.sub(link, part) for part in parts[::2]]
            lines[number] = "".join(parts)
        _ = page.write_text("\n".join(lines))
    return problems


def abbreviations() -> str:
    """An abbreviation for each term of the glossary and its plural, with its meaning as plain
    text, so hovering over the term on any page shows what it means."""
    lines: list[str] = []
    for match in TERM.finditer((ROOT / GLOSSARY).read_text()):
        term, meaning = str(match[1]), str(match[2])
        text = " ".join(meaning.replace("**", "").split())
        lines += [f"*[{term}]: {text}", f"*[{term}s]: {text}"]
    return "\n".join(lines) + "\n"


class Loads(HTMLParser):
    """What an HTML page has the browser fetch: each URL with its line."""

    def __init__(self) -> None:
        super().__init__()
        self.found: list[tuple[int, str]] = []
        self.in_style: bool = False

    def note(self, url: str) -> None:
        self.found.append((self.getpos()[0], url.strip()))

    @override
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        for name in ("src", "poster"):
            if values.get(name, ""):
                self.note(values[name])
        if tag == "object" and values.get("data", ""):
            self.note(values["data"])
        for candidate in values.get("srcset", "").split(","):
            if candidate.strip():
                self.note(candidate.split()[0])
        if tag == "link" and values.get("href", ""):
            rel = set(values.get("rel", "").lower().split())
            if not rel or not rel <= LINK_ONLY:
                self.note(values["href"])
        for url in css_urls(values.get("style", "")):
            self.note(url)
        self.in_style = tag == "style"

    @override
    def handle_endtag(self, tag: str) -> None:
        if tag == "style":
            self.in_style = False

    @override
    def handle_data(self, data: str) -> None:
        if self.in_style:
            for url in css_urls(data):
                self.note(url)


def external_loads(site: Path) -> list[str]:
    found = [
        f"{sheet.relative_to(site).as_posix()}: loads {url} from another host"
        for sheet in sorted(site.rglob("*.css"))
        for url in css_urls(sheet.read_text(errors="replace"))
        if urlsplit(url).netloc
    ]
    for page in sorted(site.rglob("*.html")):
        loads = Loads()
        loads.feed(page.read_text())
        name = page.relative_to(site).as_posix()
        found.extend(
            f"{name}:{line}: loads {url} from another host"
            for line, url in loads.found
            if urlsplit(url).netloc
        )
    return found


class _Config(BaseModel):
    nav: list[JsonValue]
    repo_url: str


class _ConfigFile(BaseModel):
    project: _Config


def nav_pages(entries: JsonValue) -> Iterator[str]:
    """Every page path of a nav: a list of paths and of {title: path or list} tables."""
    match entries:
        case str():
            yield entries
        case list():
            for entry in entries:
                yield from nav_pages(entry)
        case dict():
            for value in entries.values():
                yield from nav_pages(value)
        case _:
            pass


def left_out() -> list[str]:
    config = _ConfigFile.model_validate(tomllib.loads((ROOT / CONFIG).read_text()))
    nav = set(nav_pages(config.project.nav))
    pages = (path.relative_to(ROOT / DOCS).as_posix() for path in (ROOT / DOCS).rglob("*.md"))
    return sorted(page for page in pages if page not in nav)


def prefix_not_found_page(site: Path, prefix: str) -> None:
    page = site / NOT_FOUND_PAGE
    if page.is_file():
        _ = page.write_text(ROOT_PATH.sub(lambda m: m[1] + prefix, page.read_text()))


def refusal(target: Path) -> str | None:
    """Why build must not replace the target: it is neither missing, empty nor a build."""
    if not target.exists():
        return None
    if not target.is_dir():
        return f"{target} is not a directory"
    if not any(target.iterdir()) or (target / BUILD_MARKER).is_file():
        return None
    return f"{target} is not empty and not a previous build (it lacks {BUILD_MARKER})"


def replace(target: Path, site: Path) -> None:
    """Put a copy of the built site at target, the old one stays until the copy is in place."""
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{target.name}-", dir=target.parent))
    # inside the staging directory, so no folder of another name is ever deleted
    old = staging / "old"
    try:
        _ = shutil.copytree(site, staging / "site")
        moved = target.exists()
        if moved:
            _ = target.replace(old)
        try:
            _ = (staging / "site").replace(target)
        except BaseException:
            if moved:
                _ = old.replace(target)
            raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def report(problems: list[str], hint: str = "") -> bool:
    for problem in problems:
        print(f"docs-site: {problem}{hint}", file=sys.stderr)
    return bool(problems)


def build(target: Path | None) -> int:
    if target is not None and (why := refusal(target)) is not None:
        print(f"docs-site: {why}, nothing was built", file=sys.stderr)
        return 1
    prefix = os.environ.get(PREFIX_ENV, "").strip() or "/"
    if not VALID_PREFIX.fullmatch(prefix):
        print(
            f"docs-site: {PREFIX_ENV} {prefix!r} must start and end with a slash", file=sys.stderr
        )
        return 1
    if report([f"docs/{page} is not in the nav of {CONFIG}" for page in left_out()]):
        return 1
    with tempfile.TemporaryDirectory(prefix="aim-docs-site-") as temp:
        project = Path(temp)
        _ = shutil.copyfile(ROOT / CONFIG, project / CONFIG)
        _ = shutil.copytree(ROOT / DOCS, project / DOCS)
        _ = shutil.copytree(ROOT / OVERRIDES, project / OVERRIDES)
        _ = shutil.copyfile(ROOT / GLOSSARY, project / GLOSSARY)
        _ = (project / ABBREVIATIONS).write_text(abbreviations())
        ref = os.environ.get(REF_ENV, "").strip() or "main"
        if report(link_adrs(project / DOCS, ref)):
            return 1
        if report(render_diagrams(project / DOCS)):
            return 1
        if subprocess.run(["zensical", "build", "--strict"], cwd=project, check=False).returncode:
            return 1
        site = project / "site"
        if report(external_loads(site), ", the site must load nothing from another host"):
            return 1
        prefix_not_found_page(site, prefix)
        (site / BUILD_MARKER).touch()
        if target is not None:
            replace(target, site)
            print(f"docs-site: built into {target}")
    return 0


def main(args: list[str]) -> int:
    if args[:1] == ["build"] and len(args) <= 2:
        return build(Path(args[1]).absolute() if len(args) == 2 else None)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
