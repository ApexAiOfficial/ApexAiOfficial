#!/usr/bin/env python3
"""Build the SVG faceplates used by the ApexAi GitHub profile README.

Every file in assets/ is generated here from the apexaiofficial.com design system:
graphite faceplates, expanded Archivo nameplates, Martian Mono data, and signal blue
for authority paths.

Text is drawn as vector outlines from the site's own typefaces (tools/fonts, OFL), so the
images look the same in every browser and in the GitHub mobile apps, which never load
fonts inside an <img>.

The tables below mirror the website's content modules, which describe every product as it
is when finished, as apexaiofficial.com describes it: /products (each product's plain description,
job, capabilities, first workflow, access surfaces and system path), /apexsdk (the code libraries),
/plugins (the agent plugins) and each product's Get started block (how each product starts).
Change the website first, then rebuild here. Nothing here carries a status, a version, a
date or a price, and a run deletes any asset it no longer writes.

    python3 -m venv .venv
    .venv/bin/pip install -r tools/requirements.txt
    .venv/bin/python tools/build.py
"""

from __future__ import annotations

import io
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
OUT = ROOT / "assets"

# ---------------------------------------------------------------------------
# Tokens (apexaiofficial.com's design system)

VOID = "#05070a"
GROUND = "#080b0e"
PANEL = "#0c1015"
PANEL_HI = "#10161c"
SEAM = "#19202a"
SEAM_HI = "#232c37"
SEAM_LIT = "#35414e"
ROUTE = "#33414f"
TEXT = "#e8edf2"
TEXT_2 = "#a3afbb"
TEXT_3 = "#7a8794"
SIGNAL = "#72aaff"
SIGNAL_HI = "#b4d2ff"

W = 880  # README column is ~846px on github.com; images scale to fit.
NW = 420  # Narrow variants, served below 640px through <picture>; phones show them at ~0.85x.
NEDGE = 30  # Narrow text edge: 14px inset margin + 16px cell padding.
NIN = 14
EDGE = 44  # Shared left text edge: 24px inset margin + 20px cell padding.

SITE = "https://apexaiofficial.com"

# ---------------------------------------------------------------------------
# Content (apexaiofficial.com/products), Shop Bot first as on the website.
#
# plain, who, job and capabilities are the product's own words; workflow and steps are its first workflow, and gate
# marks the step where the product's authority check stands. surfaces are the finished product's ways in, and
# execution and evidence its system path. No product carries a status.

PRODUCTS = [
    {
        "slug": "shop",
        "name": "Shop Bot",
        "code": "SHOP",
        "category": "Digital commerce on Telegram",
        "plain": "Shop Bot gives you your own Telegram store bot for digital products. Buyers pay with Telegram Stars and "
                 "get their file or key at once, and ApexAi runs the store for you.",
        "who": "For anyone who sells digital products: ebooks, courses, templates, music, software and license keys, "
               "memberships.",
        "job": "Sell digital products where customers already are, take payment in Telegram Stars, and deliver exactly "
               "what was paid for, once, with a record of every charge, delivery, and refund.",
        "workflow": "Order to delivery",
        "steps": [
            "Customer checks out",
            "Signed Stars invoice",
            "Pre-checkout check",
            "Telegram charges Stars",
            "Receipt on the ledger",
            "Files and keys delivered",
        ],
        "gate": 2,
        "capabilities": [
            "A store inside Telegram",
            "Stars payments on a ledger",
            "Delivery on payment",
            "Memberships",
            "Refunds that revoke access",
            "Run the store from Telegram",
        ],
        # Each managed store also has its own merchant API and MCP endpoint, never part of ApexAPI or ApexMCP.
        "surfaces": ["operator"],
        "execution": ["checkout", "delivery", "refund"],
        "evidence": ["Stars ledger", "audit"],
    },
    {
        "slug": "communications",
        "name": "Communications",
        "code": "COMMS",
        "category": "Customer support and business messaging",
        "plain": "Communications gives your team one shared inbox for customers who reach you on Telegram, by text, on "
                 "WhatsApp, by phone or by email. Replies go out from your own business accounts, with consent and "
                 "opt-outs handled for every message, and your own AI can help if you want it.",
        "who": "For small and mid-size businesses that talk to their customers by message.",
        "job": "Answer and reach customers on the right channel, with permission, and know afterward exactly what was "
               "sent, what came back, who wrote it, and why each send was allowed.",
        "workflow": "Support conversation",
        "steps": [
            "Customer writes in",
            "Conversation opened or reopened",
            "Teammate, automation, or your AI answers",
            "Consent and Trust and Safety gate",
            "Sent from the number they wrote to",
            "Reply recorded, with who wrote it",
        ],
        "gate": 3,
        "capabilities": [
            "A shared support inbox",
            "Six channels, one inbox",
            "Your providers, set up for you",
            "Your team, wherever it works",
            "Your own AI, if you want it",
            "Contacts, consent, suppression",
            "Trust, history, and audit",
        ],
        "surfaces": ["webAdmin", "operator", "api", "mcp"],
        "execution": ["Telegram", "SMS", "WhatsApp", "voice", "email"],
        "evidence": ["conversations", "delivery state", "audit"],
    },
    {
        "slug": "scrawl",
        "name": "Scrawl",
        "code": "DATA",
        "category": "Web-data operations",
        "plain": "Scrawl turns websites into clean data you can use: a page as plain text or tidy fields, a whole site "
                 "mapped and collected, and answers drawn from what you collected, with the source of each one.",
        "who": "For anyone who needs information from websites they are allowed to collect, gathered carefully and kept "
               "in order.",
        "job": "Collect web content you are allowed to collect, and keep what was collected: the text, the records, the "
               "files, and where each one came from.",
        "workflow": "URL to structured data",
        "steps": [
            "Send a URL and a schema",
            "Check account, proxy, and target",
            "Fetch once through your proxy",
            "Convert to Markdown",
            "Extract with your own AI",
            "Validate against the schema",
        ],
        "gate": 1,
        "capabilities": [
            "One call, usable content",
            "Your own AI",
            "Versioned datasets",
            "Jobs that finish once",
            "Files and media",
            "Your own proxy",
        ],
        "surfaces": ["operator", "api", "mcp"],
        "execution": ["scrape", "map", "crawl", "extract"],
        "evidence": ["artifacts", "dataset versions"],
    },
    {
        "slug": "devops",
        "name": "DevOps",
        "code": "OPS",
        "category": "Autonomous operations",
        "plain": "DevOps watches the systems you connect, fixes only the failures you have allowed it to fix, checks for "
                 "itself that each fix worked, and keeps a record of everything it did. ApexAi runs it for you.",
        "who": "For businesses whose systems must keep working without someone watching them all day.",
        "job": "Keep systems in their intended state without giving automation open-ended power: notice what is wrong, "
               "apply only a remedy that is allowed, and call it fixed only when a fresh observation shows that it is.",
        "workflow": "Incident to verified resolution",
        "steps": [
            "Declared condition fails",
            "One incident opened",
            "Allowed remedy selected",
            "One-time permission issued",
            "Action run within its bound",
            "Fresh verification",
            "Waiting period held",
            "Closed with evidence",
        ],
        "gate": 3,
        "capabilities": [
            "Detection with one identity per incident",
            "Remedies in a fixed order",
            "Authorized, bounded execution",
            "Verification by observation",
            "Rollback, compensation, escalation",
            "Supervision that survives restarts",
        ],
        "surfaces": ["api", "mcp"],
        "execution": ["remedy", "rollback", "compensation"],
        "evidence": ["verification", "audit"],
    },
]

# How each product starts (each product's Get started block on apexaiofficial.com): the only sentence here about what a customer can do
# now, under the block's eyebrow. No price, ever: the Stores bot shows it in Telegram before the merchant pays.
#
# Shop Bot's free first week (approved for the profile by the owner) is the one time-bound offer on the profile, which is
# static: while the Stores bot offers the free trial, SHOP_TRIAL_DAYS is its day count, and the Shop plate and Get
# started row say so. When the trial closes, set SHOP_TRIAL_DAYS to None, rebuild, and take the trial out of the
# README's Shop and start alt texts.
SHOP_TRIAL_DAYS: int | None = 7
GET_STARTED_SHOP_OPEN = ("Open @ApexAiStores_bot in Telegram to create your store. The price is shown in Telegram before "
                         "you pay.")
# The site's trial sentence (content/availability.ts, getStartedText.shopTrial), with the trial's two limits from the
# Stores bot: once per Telegram account, and a limited number of free trials at a time ("Free trials are all taken").
GET_STARTED_SHOP = (f"Try it free for {SHOP_TRIAL_DAYS} days in @ApexAiStores_bot: once per Telegram account, with limited "
                    "free spots at a time. After that, the price is shown in Telegram before you pay."
                    if SHOP_TRIAL_DAYS else GET_STARTED_SHOP_OPEN)
GET_STARTED_SOON = "Follow updates on Telegram."
GET_STARTED = {"shop": GET_STARTED_SHOP, "communications": GET_STARTED_SOON, "scrawl": GET_STARTED_SOON,
               "devops": GET_STARTED_SOON}
assert set(GET_STARTED) == {p["slug"] for p in PRODUCTS}, "every product has its Get started sentence"
# The eyebrow, as the site's block has it: "Opening soon" when the only way is the updates channel, else "Get started".
GET_STARTED_EYEBROW = {slug: "Opening soon" if text == GET_STARTED_SOON else "Get started" for slug, text in GET_STARTED.items()}

# Rows under a product plate's capabilities: Shop Bot's free first week while it lasts, and its affiliate program
# (apexaiofficial.com/shop/affiliates: Telegram's own Affiliate Program on @ApexAiStores_bot, 30% for 6 months). The
# README links the program under the Shop plate; the plate itself links to /shop.
SHOP_AFFILIATE = ("Have an audience? Earn 30% for 6 months: your share of the Stars each seller you refer spends in "
                  "@ApexAiStores_bot, through Telegram's own Affiliate Program.")
PRODUCT_NOTES = {
    "shop": ([("Free first week", f"Your first {SHOP_TRIAL_DAYS} days are free, once per Telegram account, with limited "
               "free spots at a time.")] if SHOP_TRIAL_DAYS else [])
            + [("Affiliates", SHOP_AFFILIATE)],
}
assert set(PRODUCT_NOTES) <= {p["slug"] for p in PRODUCTS}, "notes belong to a product"

HERO_HEAD = "Commerce, communications, web data, and operations."
HERO_LEDE = ("Shop Bot gives you your own Telegram store bot for digital products. Communications gives your team one "
             "shared inbox for every way your customers reach you. Scrawl turns websites into clean data you can use. "
             "DevOps finds what broke, fixes it only the way you allow, and proves the fix held. ApexAi runs each of "
             "them for you.")
HERO_RULE = "Each product owns its gate: every caller passes the same product policy."
HERO_NOTE = "Each Shop Bot store also has its own merchant API and MCP endpoint, never part of ApexAPI or ApexMCP."
HERO_TITLE = "ApexAi: commerce, communications, web data, and operations"
HERO_DESC = ("ApexAi makes Shop Bot, Communications, Scrawl, and DevOps, and runs each of them. People use Shop Bot, "
             "Communications, and Scrawl in Telegram, and Communications also in its web console; software reaches "
             "Communications, Scrawl, and DevOps through ApexAPI, and AI agents through ApexMCP. Every caller passes "
             "the product's own gate. " + HERO_NOTE)

# Section heads: legend, statement, lede, and a quieter note. None leaves a part out.
HEADS = {
    "start": ("How to start", "Get started in Telegram.", None, None),
    # apexaiofficial.com/apexsdk's opening: the code libraries only (AGENTS.md product model 8).
    "apexsdk": ("Code libraries", "Public code libraries for ApexAi products.",
                "ApexSDK is the catalog of ApexAi's public SDKs: libraries, and for Scrawl a command-line tool, that put "
                "a product's contract into your code. Each belongs to one product, talks only to that product, and is "
                "open source on GitHub.",
                "ApexAi operates each product: Scrawl, DevOps, and every Shop Bot store. The products themselves are "
                "proprietary and are never in a library or a plugin."),
    # apexaiofficial.com/plugins' opening: the agent plugins' home (AGENTS.md product model 5).
    "plugins": ("Agent plugins", "Let your AI assistant work with an ApexAi product.",
                "A plugin lets an AI assistant such as Claude Code or OpenAI Codex work with one ApexAi product for you: "
                "ask how your Shop Bot store is doing, collect web data with Scrawl, or ask what DevOps did and why. "
                "Each is open source on GitHub, and it can only do what the product lets you do.", None),
    "open": ("Open source", "Guides, kits, and tools you can use today.", None, None),
}
FOOTER_LINES = ("Four products for commerce, communications, web data, and operations, each run by ApexAi.",)

CALLERS = [
    ("Operator", "Telegram · web console"),
    ("ApexAPI", "software · typed HTTP"),
    ("ApexMCP", "agents · MCP tools"),
]
# Each caller's route into a product is one of the finished product's surfaces, as on the website's Authority Path.
CALLER_SURFACES = ["operator", "api", "mcp"]
# (caller index, product index) pairs with a route. DevOps has no operator surface; Shop Bot has no ApexAPI or ApexMCP.
ROUTES = {(i, j) for i, surface in enumerate(CALLER_SURFACES) for j, p in enumerate(PRODUCTS) if surface in p["surfaces"]}

REPOS = [
    ("privacy-chain", "Guide", "CC BY 4.0",
     "How online identity leaks across devices, networks, browsers, and accounts, and the controls that reduce it."),
    ("telegram-bot-tutorial", "Tutorial", "Python · MIT",
     "Build a Telegram bot in Python from zero to deployed, with a runnable example at every stage."),
    ("termux-kit", "Kit", "Shell · MIT",
     "Turn Android Termux into a practical workbench: local services, a dev stack, helper scripts, and safe backups."),
    ("termux-telegram-bot", "Kit", "Shell · MIT",
     "Deploy and operate one Python Telegram bot on Android Termux, with strict token safety."),
    ("cookie-manager", "CLI", "Python",
     "Inspect, export, and replay browser cookies you control, with redacted values and correctly scoped replay."),
]

# The developer kits (content/apexsdk.ts on apexaiofficial.com), in the README's product order: the code libraries
# (kind "SDK", listed on /apexsdk) and the agent plugins (listed on /plugins), each in its own section. Each card shows
# the kit's thesis (title) and its distribution, both verbatim, under the Apache License 2.0 in every LICENSE file.
# DevOps kits are described by function only: never the engine's package, modules, tools, settings, commands, or versions.
KIT_LICENCE = "Apache License 2.0"
KITS = [
    {"repo": "shop-sdk", "kind": "SDK", "meta": "Python · Apache-2.0", "name": "Shop SDK",
     "title": "Run your Shop Bot store from Python.",
     "distribution": "Installs from a release tag of its GitHub repository. Not on PyPI."},
    {"repo": "shop-plugin", "kind": "Agent plugin", "meta": "Claude Code · Apache-2.0", "name": "Shop agent plugin",
     "title": "Let Claude Code help run your Shop Bot store.",
     "distribution": "Installs from its GitHub repository, which is its own Claude Code plugin marketplace. Not in "
                     "Anthropic's plugin directory."},
    {"repo": "scrawl-sdk", "kind": "SDK", "meta": "Python · TypeScript · Apache-2.0", "name": "Scrawl SDKs and CLI",
     "title": "Call Scrawl from Python, TypeScript, or a terminal.",
     "distribution": "Installs from its GitHub repository: a release, a tag, or a clone. Not on PyPI or npm."},
    {"repo": "scrawl-plugin", "kind": "Agent plugin", "meta": "Claude Code · Codex · Apache-2.0",
     "name": "Scrawl agent plugin",
     "title": "Scrawl for Claude Code and OpenAI Codex.",
     "distribution": "Installs from its GitHub repository, which is its own plugin marketplace for Claude Code and "
                     "Codex. Not in Anthropic's or OpenAI's plugin directories."},
    {"repo": "devops-sdk", "kind": "SDK", "meta": "Python · Linux · Apache-2.0", "name": "DevOps SDK",
     "title": "Connect your systems to DevOps.",
     "distribution": "Installs from a version tag of its GitHub repository. Not on PyPI or any other package index."},
    {"repo": "devops-plugin", "kind": "Agent plugin", "meta": "Claude Code · Apache-2.0", "name": "DevOps agent plugin",
     "title": "Ask an AI agent what DevOps did, and why.",
     "distribution": "Installs from its GitHub repository, which is its own Claude Code plugin marketplace. Not in "
                     "Anthropic's plugin directory or the MCP Registry. Runs where ApexAi operates DevOps."},
]

# ---------------------------------------------------------------------------
# Type: HarfBuzz shaping, outlines emitted once per document as <defs> and reused.


class Face:
    def __init__(self, filename: str):
        tt = TTFont(FONTS / filename)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        self.face = hb.Face(buf.getvalue())
        self.upem = self.face.upem
        self._fonts: dict[tuple, hb.Font] = {}

    def font(self, wght: float, wdth: float) -> hb.Font:
        key = (wght, wdth)
        if key not in self._fonts:
            font = hb.Font(self.face)
            font.set_variations({"wght": wght, "wdth": wdth})
            self._fonts[key] = font
        return self._fonts[key]


FACES = {"sans": Face("archivo-variable-latin.woff2"), "mono": Face("martian-mono-variable-latin.woff2")}


class PathPen:
    """Collects a glyph outline as SVG path data, flipped to y-down, in font units."""

    def __init__(self):
        self.d: list[str] = []

    @staticmethod
    def _p(pt):
        return f"{round(pt[0])} {round(-pt[1])}"

    def moveTo(self, p):
        self.d.append("M" + self._p(p))

    def lineTo(self, p):
        self.d.append("L" + self._p(p))

    def qCurveTo(self, *pts):
        # HarfBuzz emits one off-curve point per call.
        self.d.append("Q" + " ".join(self._p(p) for p in pts))

    def curveTo(self, *pts):
        self.d.append("C" + " ".join(self._p(p) for p in pts))

    def closePath(self):
        self.d.append("Z")

    def endPath(self):
        pass


def shape(text: str, face: str, wght: float, wdth: float):
    f = FACES[face].font(wght, wdth)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(f, buf, {"kern": True, "liga": True})
    return f, buf.glyph_infos, buf.glyph_positions


def measure(text: str, size: float, face: str = "sans", wght: float = 400, wdth: float = 100, track: float = 0.0) -> float:
    _, infos, positions = shape(text, face, wght, wdth)
    upem = FACES[face].upem
    advance = sum(p.x_advance for p in positions)
    return (advance + track * upem * max(len(infos) - 1, 0)) * size / upem


def wrap(text: str, width: float, size: float, **style) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and measure(candidate, size, **style) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    assert all(measure(line, size, **style) <= width for line in lines), f"a word is wider than {width}px: {text!r}"
    return lines


def fit(text: str, width: float, largest: float, **style) -> float:
    """Largest size (<= `largest`) at which `text` fits in `width`."""
    return min(largest, largest * width / measure(text, largest, **style))


def flow_lines(items: list[str], width: float, size: float = 10.5) -> list[str]:
    """Join a system path's items with middots, as many to a line as fit in `width` of Martian Mono."""
    lines: list[str] = []
    for item in items:
        candidate = f"{lines[-1]} · {item}" if lines else item
        if lines and measure(candidate, size, face="mono", wdth=88) <= width:
            lines[-1] = candidate
        else:
            lines.append(item)
    assert all(measure(line, size, face="mono", wdth=88) <= width for line in lines), f"{items}: an item is too wide"
    return lines


# ---------------------------------------------------------------------------
# Documents

WRITTEN: set[str] = set()


class Doc:
    def __init__(self, width: float, height: float, title: str, desc: str = ""):
        self.w, self.h = width, height
        self.title, self.desc = title, desc
        self.defs: list[str] = []
        self.glyphs: dict[tuple, str] = {}
        self.body: list[str] = []
        self.style = ""

    def add(self, *parts: str):
        self.body.extend(parts)

    def _glyph(self, face: str, font: hb.Font, wght, wdth, gid: int) -> str | None:
        key = (face, wght, wdth, gid)
        if key not in self.glyphs:
            pen = PathPen()
            font.draw_glyph_with_pen(gid, pen)
            if not pen.d:
                self.glyphs[key] = ""
            else:
                ident = f"g{len(self.glyphs)}"
                self.glyphs[key] = ident
                self.defs.append(f'<path id="{ident}" d="{"".join(pen.d)}"/>')
        return self.glyphs[key] or None

    def text(self, s: str, x: float, y: float, size: float, *, face: str = "sans", wght: float = 400,
             wdth: float = 100, track: float = 0.0, fill: str = TEXT, anchor: str = "start", extra: str = "") -> float:
        """Draw one line of text with its baseline at y. Returns the drawn width in px."""
        font, infos, positions = shape(s, face, wght, wdth)
        upem = FACES[face].upem
        width = measure(s, size, face, wght, wdth, track)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        uses, pen_x = [], 0.0
        for info, pos in zip(infos, positions):
            assert info.codepoint, f"{s!r}: a character has no glyph in {face}"
            ident = self._glyph(face, font, wght, wdth, info.codepoint)
            if ident:
                gx = pen_x + pos.x_offset
                gy = -pos.y_offset
                uses.append(f'<use xlink:href="#{ident}" x="{gx:.0f}"' + (f' y="{gy:.0f}"' if gy else "") + "/>")
            pen_x += pos.x_advance + track * upem
        scale = size / upem
        self.body.append(
            f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.5f})" fill="{fill}"{extra}>' + "".join(uses) + "</g>"
        )
        return width

    def lines(self, lines: list[str], x: float, y: float, size: float, leading: float, **style) -> float:
        """Draw consecutive lines; returns the baseline of the last one."""
        for i, line in enumerate(lines):
            self.text(line, x, y + i * leading, size, **style)
        return y + (len(lines) - 1) * leading

    def render(self) -> str:
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w:g}" height="{self.h:g}" viewBox="0 0 {self.w:g} {self.h:g}" '
            f'role="img" aria-labelledby="t d">'
        )
        parts = [head, f'<title id="t">{esc(self.title)}</title>', f'<desc id="d">{esc(self.desc or self.title)}</desc>']
        if self.style:
            parts.append(f"<style>{self.style}</style>")
        parts.append("<defs>" + "".join(self.defs) + "</defs>")
        parts.extend(self.body)
        parts.append("</svg>")
        return "".join(parts) + "\n"

    def save(self, name: str):
        (OUT / name).write_text(self.render(), encoding="utf-8")
        WRITTEN.add(name)
        print(f"assets/{name}  {self.w:g}x{self.h:g}  {len(self.render()) / 1024:.1f} KB")


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------------------
# Shared components


def legend(doc: Doc, s: str, x: float, y: float, fill: str = TEXT_3, size: float = 11, anchor: str = "start") -> float:
    """Engraved faceplate legend: fully expanded caps. The brand keeps its casing."""
    return doc.text(s.upper(), x, y, size, wght=620, wdth=125, track=0.15, fill=fill, anchor=anchor)


def legend_width(s: str, size: float = 11) -> float:
    return measure(s.upper(), size, wght=620, wdth=125, track=0.15)


def plate(doc: Doc, fill: str = PANEL, glow: tuple[float, float] | None = None, radius: float = 14):
    w, h = doc.w, doc.h
    doc.add(f'<rect x=".5" y=".5" width="{w - 1:g}" height="{h - 1:g}" rx="{radius}" fill="{fill}" stroke="{SEAM_HI}"/>')
    if glow:
        doc.defs.append(
            f'<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{glow[0]:g}" cy="{glow[1]:g}" r="{max(w, h) * .62:g}">'
            f'<stop offset="0" stop-color="{SIGNAL}" stop-opacity=".13"/><stop offset=".55" stop-color="{SIGNAL}" stop-opacity=".03"/>'
            f'<stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></radialGradient>'
        )
        doc.add(f'<rect x="1" y="1" width="{w - 2:g}" height="{h - 2:g}" rx="{radius - .5}" fill="url(#glow)"/>')
    # Faint machined top highlight.
    doc.add(f'<path d="M{radius} 1.5H{w - radius}" stroke="#fff" stroke-opacity=".06"/>')


def brand_mark(doc: Doc, x: float, y: float, size: float, stroke: float = 2.2):
    s = size / 24
    doc.add(
        f'<g transform="translate({x:g} {y:g}) scale({s:.4f})" fill="none" stroke-width="{stroke}">'
        f'<path d="M4.4 20.6 12 3.4l7.6 17.2" stroke="{TEXT}" stroke-linejoin="miter" stroke-miterlimit="12"/>'
        f'<path d="M4.9 14.6h14.2" stroke="{SIGNAL}"/></g>'
    )


def ext_arrow(doc: Doc, x: float, y: float, size: float, color: str):
    """North-east arrow (↗) for links that leave GitHub. (x, y) is the bottom-left corner."""
    doc.add(
        f'<path d="M{x:.1f} {y:.1f}L{x + size:.1f} {y - size:.1f}M{x + size * .3:.1f} {y - size:.1f}H{x + size:.1f}V{y - size * .7:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def link_hint(doc: Doc, address: str, x_end: float, y: float, size: float = 10.5) -> float:
    """Where the image links, in mono, ending in an external arrow at `x_end`. Returns its left edge."""
    w = doc.text(address, x_end - 16, y, size, face="mono", wdth=88, fill=TEXT_3, anchor="end")
    ext_arrow(doc, x_end - 8, y - .5, 7.5, TEXT_3)
    return x_end - 16 - w


def code_tag(doc: Doc, code: str, x: float, top: float) -> float:
    """A product's short code in an engraved outline, as on the website's nameplates. Returns its width."""
    tag_w = measure(code, 9, wght=640, wdth=118, track=0.1) + 14
    doc.add(f'<rect x="{x + .5:.1f}" y="{top + .5:.1f}" width="{tag_w:.1f}" height="18" rx="3" fill="none" stroke="{SEAM_LIT}"/>')
    doc.text(code, x + 7, top + 12.5, 9, wght=640, wdth=118, track=0.1, fill=TEXT_2)
    return tag_w


def hline(doc: Doc, x1: float, x2: float, y: float, color: str = SEAM):
    doc.add(f'<path d="M{x1:g} {y + .5:g}H{x2:g}" stroke="{color}"/>')


def vline(doc: Doc, x: float, y1: float, y2: float, color: str = SEAM):
    doc.add(f'<path d="M{x + .5:g} {y1:g}V{y2:g}" stroke="{color}"/>')


def inset(doc: Doc, x: float, y: float, w: float, h: float, fill: str = GROUND, radius: float = 10):
    doc.add(f'<rect x="{x + .5:g}" y="{y + .5:g}" width="{w - 1:g}" height="{h - 1:g}" rx="{radius}" fill="{fill}" stroke="{SEAM_HI}"/>')


def section_head(doc: Doc, key: str, y: float = 52, edge: float = EDGE, size: float = 30, body: float = 15) -> float:
    """Legend, statement, and optional lede and note at the top of a plate. Returns the last baseline."""
    code, title, lede, note = HEADS[key]
    width = min(700, doc.w - 2 * edge)
    legend(doc, code, edge, y, size=11 if size >= 30 else 10)
    y += 16 + size
    y = doc.lines(wrap(title, width, size, wght=560, wdth=112, track=-0.032), edge - 2, y, size, size * 1.12,
                  wght=560, wdth=112, track=-0.032)
    if lede:
        y = doc.lines(wrap(lede, width, body), edge, y + body * 2.25, body, body * 1.55, fill=TEXT_2)
    if note:
        small = body - 1.5
        y = doc.lines(wrap(note, width, small), edge, y + body * 2, small, small * 1.55, fill=TEXT_3)
    return y


def head_text(key: str) -> str:
    return " ".join(part for part in HEADS[key][1:] if part)


def finish(doc: Doc, **kw):
    """Draw the plate behind everything once the document height is known."""
    doc.h = round(doc.h)
    plate_doc = Doc(doc.w, doc.h, "")
    plate(plate_doc, **kw)
    doc.body.insert(0, "".join(plate_doc.body))
    doc.defs.extend(plate_doc.defs)


def product_desc(product: dict) -> str:
    return (f"{product['plain']} {product['who']} Workflow, {product['workflow'].lower()}: "
            + ", then ".join(product["steps"]) + "."
            + "".join(f" {text}" for _, text in PRODUCT_NOTES.get(product["slug"], [])))


def product_flows(product: dict, widths: tuple[float, float]) -> tuple[list[str], list[str]]:
    """The product's execution and evidence, as many items to a line as fit each column's width."""
    return flow_lines(product["execution"], widths[0]), flow_lines(product["evidence"], widths[1])


# ---------------------------------------------------------------------------
# Assets


def hero():
    doc = Doc(W, 0, HERO_TITLE, HERO_DESC)

    # Top bar: mark and wordmark, and where the image links.
    brand_mark(doc, EDGE - 5, 20, 26)
    doc.text("ApexAi", EDGE + 32, 40, 19, wght=640, wdth=118, track=-0.012)
    link_hint(doc, "apexaiofficial.com", W - EDGE, 38)

    # Statement.
    head = ["Commerce, communications,", "web data, and operations."]
    assert " ".join(head) == HERO_HEAD
    size = min(min(fit(line, 800, 64, wght=560, wdth=112, track=-0.042) for line in head), 64)
    y = 88 + size
    for i, line in enumerate(head):
        doc.text(line, EDGE - 4, y + i * size * 1.0, size, wght=560, wdth=112, track=-0.042)
    y += size * (len(head) - 1)
    y = doc.lines(wrap(HERO_LEDE, 640, 17), EDGE, y + 46, 17, 26, fill=TEXT_2)

    # Authority Path.
    px, py, pw = 24, y + 34, W - 48
    cols = {"caller": 24, "route": 214, "gate": 332, "product": 358, "exec": 580, "evidence": 716, "end": 856}
    header_h, row_p, foot_h = 36, 111, 70
    body_h = row_p * len(PRODUCTS)  # one product row each; the three caller rows share the same height
    row_c = body_h / 3
    ph = header_h + body_h + foot_h
    inset(doc, px, py, pw, ph)

    # Column heads.
    hy = py + 23
    for key, label in [("caller", "Caller"), ("route", "Route"), ("product", "Product gate"), ("exec", "Execution"), ("evidence", "Evidence")]:
        legend(doc, label, cols[key] + (20 if key != "route" else 18) - (26 if key == "product" else 0), hy, size=9.5)
    by = py + header_h
    hline(doc, px + 1, px + pw - 1, by - 1)
    for key in ("route", "gate", "exec", "evidence"):
        vline(doc, cols[key], by, by + body_h)
    vline(doc, cols["product"], by, by + body_h, SEAM)

    # Route field grid.
    doc.defs.append(
        '<pattern id="grid" width="18" height="18" patternUnits="userSpaceOnUse">'
        f'<path d="M18 0H0V18" fill="none" stroke="{SIGNAL}" stroke-opacity=".06"/></pattern>'
    )
    doc.add(f'<rect x="{cols["route"] + 1}" y="{by}" width="{cols["gate"] - cols["route"] - 1}" height="{body_h}" fill="url(#grid)"/>')

    # Callers.
    jacks = []
    for i, (name, via) in enumerate(CALLERS):
        cy = by + row_c * i + row_c / 2
        if i:
            hline(doc, cols["caller"] + 1, cols["route"], by + row_c * i - 1)
        doc.text(name, cols["caller"] + 20, cy - 2, 17, wght=600, wdth=114, track=-0.015)
        doc.text(via, cols["caller"] + 20, cy + 17, 10.5, face="mono", wdth=88, fill=TEXT_3)
        jacks.append((cols["route"], cy))

    # Products and their gates.
    sockets = {}
    for j, product in enumerate(PRODUCTS):
        top = by + row_p * j
        if j:
            hline(doc, cols["gate"], px + pw - 1, top - 1, SEAM_HI)
        # Gate strip.
        doc.add(f'<rect x="{cols["gate"] + 1}" y="{top + (1 if j else 0)}" width="{cols["product"] - cols["gate"] - 1}" '
                f'height="{row_p - 1}" fill="#fff" fill-opacity=".022"/>')
        gx = (cols["gate"] + cols["product"]) / 2
        doc.add(f'<rect class="gate" x="{gx - 1:.1f}" y="{top + 14}" width="2" height="{row_p - 28}" rx="1" fill="{SIGNAL}"/>')
        doc.add(f'<rect class="gate-glow" x="{gx - 4:.1f}" y="{top + 14}" width="8" height="{row_p - 28}" rx="4" fill="{SIGNAL}" fill-opacity=".16"/>')
        for k in range(3):
            sockets[(k, j)] = (cols["gate"], top + row_p * (2 * k + 1) / 6)
        # Nameplate.
        cx = cols["product"] + 20
        code_tag(doc, product["code"], cx, top + 17)
        name_size = fit("Communications", cols["exec"] - cols["product"] - 40, 26, wght=600, wdth=114, track=-0.02)
        doc.text(product["name"], cx, top + 66, name_size, wght=600, wdth=114, track=-0.02)
        category = wrap(product["category"], cols["exec"] - cols["product"] - 40, 12)
        doc.lines(category, cx, top + 88 - 4 * (len(category) - 1), 12, 15, fill=TEXT_2)
        # Text starts 20px into each column and keeps 10px clear of the next seam.
        flows = product_flows(product, (cols["evidence"] - cols["exec"] - 30, cols["end"] - cols["evidence"] - 30))
        for col, lines in zip((cols["exec"], cols["evidence"]), flows):
            assert len(lines) <= 4, f"{product['name']}: too many lines for its row"
            start = top + row_p / 2 - (len(lines) - 1) * 9 + 4
            doc.lines(lines, col + 20, start, 10.5, 18, face="mono", wdth=88, fill=TEXT_2)

    # Routes: caller jack -> product socket, one for each of the finished product's surfaces.
    routes, pulses = [], []
    for i, (jx, jy) in enumerate(jacks):
        for j in range(len(PRODUCTS)):
            if (i, j) not in ROUTES:
                continue
            sx, sy = sockets[(i, j)]
            x1, x2 = jx + 6, sx - 6
            mid = (x1 + x2) / 2
            d = f"M{x1:.1f} {jy:.1f}C{mid:.1f} {jy:.1f} {mid:.1f} {sy:.1f} {x2:.1f} {sy:.1f}"
            routes.append(f'<path d="{d}" fill="none" stroke="{ROUTE}" stroke-width="1.5"/>')
            pulses.append(f'<path class="pulse p{i}" d="{d}" pathLength="100"/>')
    doc.add(*routes, *pulses)
    for jx, jy in jacks:
        doc.add(f'<circle cx="{jx}" cy="{jy:.1f}" r="5.5" fill="{PANEL}" stroke="{SEAM_LIT}" stroke-width="1.5"/>')
    for (i, j), (sx, sy) in sockets.items():
        if (i, j) in ROUTES:
            doc.add(f'<circle cx="{sx}" cy="{sy:.1f}" r="5" fill="{PANEL}" stroke="{SEAM_LIT}" stroke-width="1.5"/>')

    # Footer: the rule, and the store's own interfaces.
    fy = by + body_h
    hline(doc, px + 1, px + pw - 1, fy)
    assert measure(HERO_RULE, 12.5) < pw - 40 and measure(HERO_NOTE, 12) < pw - 40, "a footer line is wider than the path"
    doc.text(HERO_RULE, px + 20, fy + 29, 12.5, fill=TEXT_2)
    doc.text(HERO_NOTE, px + 20, fy + 50, 12, fill=TEXT_3)

    doc.h = py + ph + 24
    finish(doc, fill="#06090c", glow=(W * .2, 0))

    # One orchestrated moment: a single pulse per route, then the gates light.
    doc.style = (
        f".pulse{{fill:none;stroke:{SIGNAL_HI};stroke-width:2.5;stroke-linecap:round;stroke-dasharray:9 200;stroke-dashoffset:9}}"
        ".pulse{animation:run 1.15s cubic-bezier(.2,.7,.2,1) both}"
        ".p0{animation-delay:.5s}.p1{animation-delay:.68s}.p2{animation-delay:.86s}"
        "@keyframes run{from{stroke-dashoffset:9}to{stroke-dashoffset:-100}}"
        ".gate,.gate-glow{animation:lit .5s ease-out 1.55s both}"
        f"@keyframes lit{{from{{fill:{SEAM_LIT};fill-opacity:1}}}}"
        "@media (prefers-reduced-motion:reduce){.pulse{animation:none;display:none}.gate,.gate-glow{animation:none}}"
    )
    doc.save("hero.svg")


def button(name: str, label: str, primary: bool):
    size, h = 14, 42
    tw = measure(label, size, wght=600, wdth=106, track=-0.005)
    w = round(18 + tw + 12 + 10 + 18)
    doc = Doc(w, h, label)
    if primary:
        doc.defs.append('<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f5f8fa"/><stop offset="1" stop-color="#dde3e9"/></linearGradient>')
        doc.add(f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7" fill="url(#metal)" stroke="#c9d1d9"/>',
                f'<path d="M7 1.5H{w - 7}" stroke="#fff" stroke-opacity=".9"/>')
        color = VOID
    else:
        doc.defs.append('<linearGradient id="dark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a222b"/><stop offset="1" stop-color="#121920"/></linearGradient>')
        doc.add(f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7" fill="url(#dark)" stroke="{SEAM_LIT}"/>',
                f'<path d="M7 1.5H{w - 7}" stroke="#fff" stroke-opacity=".07"/>')
        color = TEXT
    doc.text(label, 18, h / 2 + 5, size, wght=600, wdth=106, track=-0.005, fill=color)
    ext_arrow(doc, 18 + tw + 12, h / 2 + 4.5, 8.5, color)
    doc.save(f"button-{name}.svg")
    return w


def product_plate(product: dict):
    doc = Doc(W, 0, f"{product['name']}: {product['category'].lower()}", product_desc(product))
    n = len(product["steps"])
    cw = (W - 48) / n  # rail station width
    grid = (W - 48) / 6  # the plate's columns: thirds and halves of the width, whatever the rail's length
    legend(doc, f"{product['code']} · {product['category']}", EDGE, 52)
    doc.text(product["name"], EDGE - 7, 132, 76, wght=560, wdth=125, track=-0.042)

    # The product in plain words, then who it is for and the job it does.
    y = doc.lines(wrap(product["plain"], W - 2 * EDGE, 19, wght=450), EDGE, 184, 19, 27.5, wght=450)
    half = grid * 3 - 40
    rx = 24 + grid * 3 + 20
    ly = y + 46
    legend(doc, "Who it's for", EDGE, ly, size=9.5)
    legend(doc, "The job", rx, ly, size=9.5)
    left = doc.lines(wrap(product["who"], half, 14.5), EDGE, ly + 27, 14.5, 22.5, fill=TEXT_2)
    right = doc.lines(wrap(product["job"], half, 14.5), rx, ly + 27, 14.5, 22.5, fill=TEXT_2)
    y = max(left, right) + 50

    # Stage rail: the product's workflow, in order, with its authority gate marked.
    legend(doc, product["workflow"], EDGE, y)
    ry = y + 18
    # A station's text keeps 16px clear of the next seam; an eight-station rail's narrower stations keep 8px.
    titles = [wrap(step, cw - (36 if n <= 6 else 28), 13.5, wght=600, wdth=104) for step in product["steps"]]
    rh = 68 + 19 * (max(len(t) for t in titles) - 1) + 24
    inset(doc, 24, ry, W - 48, rh)
    doc.defs.append(
        '<linearGradient id="gatewash" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{SIGNAL}" stop-opacity=".09"/><stop offset=".75" stop-color="{SIGNAL}" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="lead" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{SIGNAL}"/><stop offset="1" stop-color="{SEAM_LIT}"/></linearGradient>'
    )
    rail_y = ry + 40
    for i, lines in enumerate(titles):
        x = 24 + cw * i
        if i == product["gate"]:
            doc.add(f'<rect x="{x + 1:.1f}" y="{ry + 1}" width="{cw - 1:.1f}" height="{rh - 2}" fill="url(#gatewash)"/>')
        if i:
            vline(doc, x, ry + 1, ry + rh - 1)
        index = f"{i + 1:02d}"
        tag_x = x + cw - 24 - measure("AUTHORITY", 8, wght=640, wdth=118, track=0.1)
        # On a long rail the gate's tag does not fit beside its index; the tag then stands in for it.
        if i != product["gate"] or tag_x > x + 20 + measure(index, 10, face="mono", wdth=88) + 6:
            doc.text(index, x + 20, ry + 24, 10, face="mono", wdth=88, fill=TEXT_3)
        seg = f'M{x + (25 if i == 0 else 1):.1f} {rail_y + .5}H{x + cw:.1f}'
        doc.add(f'<path d="{seg}" stroke="{"url(#lead)" if i == 0 else SEAM_LIT}"/>')
        nx = x + 25
        if i == product["gate"]:
            doc.add(f'<rect x="{nx - 6:.1f}" y="{rail_y - 10}" width="12" height="21" rx="3" fill="{SIGNAL}" fill-opacity=".16"/>'
                    f'<rect x="{nx - 2:.1f}" y="{rail_y - 8}" width="4" height="17" rx="2" fill="{SIGNAL}"/>')
            tag = "AUTHORITY"
            tw = measure(tag, 8, wght=640, wdth=118, track=0.1)
            tx = x + cw - 14 - tw - 10
            doc.add(f'<rect x="{tx + .5:.1f}" y="{ry + 12.5}" width="{tw + 10:.1f}" height="16" rx="3" fill="none" stroke="{SIGNAL}" stroke-opacity=".5"/>')
            doc.text(tag, tx + 5, ry + 23.5, 8, wght=640, wdth=118, track=0.1, fill=SIGNAL)
        elif i == 0:
            doc.add(f'<circle cx="{nx:.1f}" cy="{rail_y + .5}" r="9" fill="{SIGNAL}" fill-opacity=".14"/>'
                    f'<circle cx="{nx:.1f}" cy="{rail_y + .5}" r="5.5" fill="{SIGNAL}"/>')
        else:
            doc.add(f'<circle cx="{nx:.1f}" cy="{rail_y + .5}" r="5" fill="{GROUND}" stroke="{SIGNAL}" stroke-width="1.5"/>')
        doc.lines(lines, x + 20, ry + 70, 13.5, 19, wght=600, wdth=104)

    # Capabilities: a quiet grid aligned to pairs of rail stations.
    caps = product["capabilities"]
    top = ry + rh + 34
    for i, cap in enumerate(caps):
        x = 24 + grid * 2 * (i % 3)
        y = top + 26 * (i // 3)
        doc.add(f'<path d="M{x + 20.5:.1f} {y - 10}v13" stroke="{SEAM_LIT}"/>')
        doc.text(cap, x + 30, y, 12.5, fill=TEXT_2)
        assert measure(cap, 12.5) < grid * 2 - 40, cap
    doc.h = top + 26 * ((len(caps) - 1) // 3) + 34

    # Notes (PRODUCT_NOTES): a ruled table, its label in a column of its own, as the start plate sets its rows.
    notes = PRODUCT_NOTES.get(product["slug"], [])
    if notes:
        ty = doc.h + 2
        first = 200
        sx = 24 + first + 20
        rows = [(label, wrap(text, W - 24 - 20 - sx, 14.5)) for label, text in notes]
        heights = [30 + 22 * len(lines) for _, lines in rows]
        inset(doc, 24, ty, W - 48, sum(heights), fill=GROUND)
        vline(doc, 24 + first, ty + 1, ty + sum(heights) - 1)
        row_top = ty
        for k, ((label, lines), h) in enumerate(zip(rows, heights)):
            if k:
                hline(doc, 25, W - 25, row_top - 1)
            assert legend_width(label, 9.5) < first - 40, label
            legend(doc, label, EDGE, row_top + h / 2 + 3.5, size=9.5)
            doc.lines(lines, sx, row_top + h / 2 - (len(lines) - 1) * 11 + 5, 14.5, 22, fill=TEXT_2)
            row_top += h
        doc.h = ty + sum(heights) + 24
    finish(doc)
    doc.save(f"{product['slug']}.svg")


def start_line(slug: str) -> str:
    """A row as text, as the plate draws it: the eyebrow, then the sentence."""
    return f"{GET_STARTED_EYEBROW[slug]}. {GET_STARTED[slug]}"


def start_desc() -> str:
    return "How to start. " + " ".join(f"{p['name']}: {start_line(p['slug'])}" for p in PRODUCTS)


def start_plate():
    """How each product starts: its Get started block's eyebrow and sentence, and nothing else about availability."""
    doc = Doc(W, 0, "How to start with each ApexAi product", start_desc())
    y = section_head(doc, "start")
    assert link_hint(doc, "apexaiofficial.com/shop", W - EDGE, 52) > EDGE + legend_width(HEADS["start"][0]) + 24
    ty = y + 34
    first = 236  # the product column; the sentence takes the rest
    sx = 24 + first + 20
    swidth = W - 24 - 20 - sx
    rows = [(product, wrap(GET_STARTED[product["slug"]], swidth, 15)) for product in PRODUCTS]
    heights = [max(80, 36 + 24 + 23 * len(lines)) for _, lines in rows]
    th = sum(heights)
    inset(doc, 24, ty, W - 48, th, fill=GROUND)
    vline(doc, 24 + first, ty + 1, ty + th - 1)
    top = ty
    for k, ((product, lines), h) in enumerate(zip(rows, heights)):
        if k:
            hline(doc, 25, W - 25, top - 1)
        code_tag(doc, product["code"], EDGE, top + h / 2 - 25)
        doc.text(product["name"], EDGE - 1, top + h / 2 + 19, 20, wght=600, wdth=114, track=-0.015)
        first_line = top + h / 2 - (len(lines) - 1) * 11.5 + 5.5 + 12
        legend(doc, GET_STARTED_EYEBROW[product["slug"]], sx, first_line - 25, size=9.5)
        doc.lines(lines, sx, first_line, 15, 23, fill=TEXT)
        top += h
    doc.h = ty + th + 24
    finish(doc)
    doc.save("start.svg")


def card_head(key: str, title: str, name: str, narrow: bool = False):
    """A slim head plate introducing a block of repository cards."""
    doc = Doc(NW if narrow else W, 0, title, head_text(key))
    y = section_head(doc, key, y=40 if narrow else 44, edge=NEDGE if narrow else EDGE, size=21 if narrow else 24,
                     body=13.5 if narrow else 15)
    doc.h = y + (24 if narrow else 28)
    finish(doc)
    doc.save(f"{name}-narrow.svg" if narrow else f"{name}.svg")


def open_source_head(narrow: bool = False):
    card_head("open", "Open source from ApexAi", "open-source", narrow)


def apexsdk_head(narrow: bool = False):
    card_head("apexsdk", "ApexSDK: code libraries from ApexAi", "apexsdk", narrow)


def plugins_head(narrow: bool = False):
    card_head("plugins", "Agent plugins from ApexAi", "plugins", narrow)


LIBRARIES = [kit for kit in KITS if kit["kind"] == "SDK"]
PLUGINS = [kit for kit in KITS if kit["kind"] == "Agent plugin"]
assert len(LIBRARIES) + len(PLUGINS) == len(KITS), "every kit is a code library or an agent plugin"


def card_top(doc: Doc, name: str, kind: str, meta: str):
    """A repository card's legend, its meta line, and its name."""
    w = doc.w
    kind_w = legend(doc, kind, 24, 36, size=9.5)
    meta_w = doc.text(meta, w - 24, 36, 10, face="mono", wdth=88, fill=TEXT_3, anchor="end")
    assert 24 + kind_w + 16 < w - 24 - meta_w, f"{name}: kind and meta labels collide"
    size = min(21, fit(name, w - 48, 21, wght=600, wdth=112, track=-0.02))
    doc.text(name, 23, 72, size, wght=600, wdth=112, track=-0.02)


def repo_card(name: str, kind: str, meta: str, desc: str):
    w, h = 412, 150
    doc = Doc(w, h, f"{name}: {kind.lower()}", desc)
    card_top(doc, name, kind, meta)
    lines = wrap(desc, w - 48, 13.5)
    assert len(lines) <= 2, f"{name}: description needs {len(lines)} lines; shorten it"
    doc.lines(lines, 24, 102, 13.5, 20, fill=TEXT_2)
    doc.h = h
    finish(doc, radius=12)
    doc.save(f"repo-{name}.svg")


def kit_lines(kit: dict) -> tuple[list[str], list[str]]:
    return wrap(kit["title"], 412 - 48, 14, wght=500), wrap(kit["distribution"], 412 - 48, 12.5)


def kit_height() -> float:
    """One height for every kit card, so the two-up grid stays aligned: the tallest card's text and its margin."""
    tallest = max(20 * (len(t) - 1) + 26 + 19 * (len(d) - 1) for t, d in map(kit_lines, KITS))
    return round(102 + tallest + 34)


def kit_desc(kit: dict) -> str:
    return f"{kit['title']} Open source on GitHub, under the {KIT_LICENCE}. {kit['distribution']}"


def kit_card(kit: dict, h: float):
    """A developer kit: its kind, platforms and licence, its repository, its thesis, and its distribution."""
    w = 412
    doc = Doc(w, h, f"{kit['repo']}: {kit['name']}", kit_desc(kit))
    card_top(doc, kit["repo"], kit["kind"], kit["meta"])
    title, distribution = kit_lines(kit)
    assert len(title) <= 2 and len(distribution) <= 3, f"{kit['repo']}: text too long for its card"
    y = doc.lines(title, 24, 102, 14, 20, wght=500, fill=TEXT)
    doc.lines(distribution, 24, y + 26, 12.5, 19, fill=TEXT_2)
    doc.h = h
    finish(doc, radius=12)
    doc.save(f"repo-{kit['repo']}.svg")


def index_card(name: str, title: str, desc: str, lines: list[str], h: float):
    """The card that closes a two-up grid of kits: a link to the full list, so no row is left half empty. It takes the
    kit cards' height, so the row stays aligned."""
    w = 412
    doc = Doc(w, h, title, desc)
    legend(doc, "Index", 24, 36, size=9.5)
    doc.text(title, 23, 72, 21, wght=600, wdth=112, track=-0.02)
    for line in lines:
        assert measure(line, 13.5) <= w - 48, f"{name}: {line!r} is too wide for its card"
    doc.lines(lines, 24, 102, 13.5, 20, fill=TEXT_2)
    ext_arrow(doc, w - 34, 44, 9, TEXT_3)
    doc.h = h
    finish(doc, radius=12)
    doc.save(f"repo-{name}.svg")


def all_repos_card():
    w, h = 412, 150
    doc = Doc(w, h, "All ApexAi public repositories", "Browse every public repository from ApexAi on GitHub.")
    legend(doc, "Index", 24, 36, size=9.5)
    doc.text("All public repositories", 23, 72, 21, wght=600, wdth=112, track=-0.02)
    doc.lines(["Browse everything ApexAi publishes on GitHub,", "most recently updated first."], 24, 102, 13.5, 20, fill=TEXT_2)
    ext_arrow(doc, w - 34, 44, 9, TEXT_3)
    doc.h = h
    finish(doc, radius=12)
    doc.save("repo-all.svg")


def footer(narrow: bool = False):
    w = NW if narrow else W
    doc = Doc(w, 0, "ApexAi", FOOTER_LINES[0])
    brand_mark(doc, w / 2 - 20, 34, 40)
    doc.text("ApexAi", w / 2, 118, 22, wght=640, wdth=118, track=-0.012, anchor="middle")
    y = 150
    for line in wrap(FOOTER_LINES[0], w - 2 * NEDGE, 14 if not narrow else 13):
        doc.text(line, w / 2, y, 14 if not narrow else 13, fill=TEXT_2, anchor="middle")
        y += 20
    # Any further lines are quieter notes beneath the statement; the plate keeps 32px below the last baseline.
    for note in FOOTER_LINES[1:]:
        doc.text(note, w / 2, y + 6, 12.5 if not narrow else 12, fill=TEXT_3, anchor="middle")
        y += 26
    doc.h = y + 12
    finish(doc, fill="#06090c", glow=(w / 2, 40))
    doc.save("footer-narrow.svg" if narrow else "footer.svg")


# ---------------------------------------------------------------------------
# Narrow variants (phones). Same content and vocabulary, restacked the way the website
# does below 60rem: callers become a row and routes collapse into sockets on each
# product gate, rails turn vertical, and tables split into labelled rows.


def hero_narrow():
    doc = Doc(NW, 0, HERO_TITLE, HERO_DESC)
    brand_mark(doc, NEDGE - 5, 18, 24)
    doc.text("ApexAi", NEDGE + 29, 36, 17, wght=640, wdth=118, track=-0.012)
    link_hint(doc, "apexaiofficial.com", NW - NEDGE, 34, size=9.5)

    head = ["Commerce,", "communications,", "web data, and", "operations."]
    assert " ".join(head) == HERO_HEAD
    size = fit("communications,", NW - 2 * NEDGE + 4, 46, wght=560, wdth=112, track=-0.042)
    y = 70 + size
    for i, line in enumerate(head):
        doc.text(line, NEDGE - 3, y + i * size, size, wght=560, wdth=112, track=-0.042)
    y = doc.lines(wrap(HERO_LEDE, NW - 2 * NEDGE, 15), NEDGE, y + size * (len(head) - 1) + 38, 15, 22.5, fill=TEXT_2)

    px, py, pw = NIN, y + 30, NW - 2 * NIN
    cw = pw / 3
    centers = [px + cw * (i + .5) for i in range(3)]
    # Callers row.
    legend(doc, "Callers", NEDGE, py + 24, size=9)
    top = py + 38
    for i, (name, via) in enumerate(CALLERS):
        x = px + cw * i
        if i:
            vline(doc, x, top, top + 62)
        doc.text(name, centers[i], top + 24, 14, wght=600, wdth=114, track=-0.015, anchor="middle")
        doc.text(via.split(" · ")[0], centers[i], top + 42, 9.5, face="mono", wdth=88, fill=TEXT_3, anchor="middle")
    y = top + 62
    blocks = []
    for j, product in enumerate(PRODUCTS):
        # Gate with one socket per caller, aligned under that caller.
        gy = y + 22
        blocks.append((y, gy))
        doc.add(f'<rect x="{px + 16}" y="{gy - 1}" width="{pw - 32}" height="2" rx="1" fill="{SIGNAL}" class="gate"/>',
                f'<rect x="{px + 16}" y="{gy - 4}" width="{pw - 32}" height="8" rx="4" fill="{SIGNAL}" fill-opacity=".14" class="gate-glow"/>')
        for i, cx in enumerate(centers):
            if (i, j) in ROUTES:
                doc.add(f'<circle cx="{cx:.1f}" cy="{gy}" r="6" fill="{GROUND}" stroke="{SIGNAL}" stroke-width="1.5"/>'
                        f'<circle cx="{cx:.1f}" cy="{gy}" r="3" fill="{SIGNAL}" class="socket"/>')
        tag_w = code_tag(doc, product["code"], NEDGE, gy + 22)
        assert NEDGE + tag_w + 10 + measure(product["category"], 12) < NW - NEDGE, f"{product['name']}: category overflows"
        doc.text(product["category"], NEDGE + tag_w + 10, gy + 35.5, 12, fill=TEXT_2)
        doc.text(product["name"], NEDGE - 1, gy + 72, 25, wght=600, wdth=114, track=-0.02)
        ex_x, ev_x = NEDGE, NEDGE + (pw - 32) * .52
        legend(doc, "Execution", ex_x, gy + 100, size=8.5)
        legend(doc, "Evidence", ev_x, gy + 100, size=8.5)
        execution, evidence = product_flows(product, (ev_x - ex_x - 12, NW - NEDGE - ev_x))
        a = doc.lines(execution, ex_x, gy + 119, 10.5, 17, face="mono", wdth=88, fill=TEXT_2)
        b = doc.lines(evidence, ev_x, gy + 119, 10.5, 17, face="mono", wdth=88, fill=TEXT_2)
        y = max(a, b) + 24
    foot = y
    y = doc.lines(wrap(HERO_RULE, pw - 32, 12), NEDGE, foot + 26, 12, 18, fill=TEXT_2)
    y = doc.lines(wrap(HERO_NOTE, pw - 32, 11.5), NEDGE, y + 24, 11.5, 17.5, fill=TEXT_3)
    ph = y + 20 - py
    # Panel and seams go underneath the content drawn above.
    under = Doc(NW, 0, "")
    inset(under, px, py, pw, ph)
    hline(under, px + 1, px + pw - 1, top - 1)
    hline(under, px + 1, px + pw - 1, top + 61, SEAM_HI)
    for btop, _ in blocks[1:]:
        hline(under, px + 1, px + pw - 1, btop - 1, SEAM_HI)
    hline(under, px + 1, px + pw - 1, foot)
    doc.body[:0] = under.body

    doc.h = py + ph + 16
    finish(doc, fill="#06090c", glow=(NW * .25, 0))
    doc.style = (
        ".gate,.gate-glow,.socket{animation:lit .6s ease-out .6s both}"
        f"@keyframes lit{{from{{fill:{SEAM_LIT}}}}}"
        "@media (prefers-reduced-motion:reduce){.gate,.gate-glow,.socket{animation:none}}"
    )
    doc.save("hero-narrow.svg")


def product_narrow(product: dict):
    doc = Doc(NW, 0, f"{product['name']}: {product['category'].lower()}", product_desc(product))
    width = NW - 2 * NEDGE
    # A long category wraps onto a second legend line rather than shrinking below legible size.
    legend_lines = wrap(f"{product['code']} · {product['category']}".upper(), width, 10, wght=620, wdth=125, track=0.15)
    for i, line in enumerate(legend_lines):
        legend(doc, line, NEDGE, 42 + 16 * i, size=10)
    size = fit("Communications", width + 6, 60, wght=560, wdth=125, track=-0.042)
    y = 58 + 16 * (len(legend_lines) - 1) + size * .74
    doc.text(product["name"], NEDGE - 4, y, size, wght=560, wdth=125, track=-0.042)
    y = doc.lines(wrap(product["plain"], width, 17, wght=450), NEDGE, y + 44, 17, 24, wght=450)
    legend(doc, "Who it's for", NEDGE, y + 38, size=9)
    y = doc.lines(wrap(product["who"], width, 13.5), NEDGE, y + 60, 13.5, 20.5, fill=TEXT_2)
    legend(doc, "The job", NEDGE, y + 36, size=9)
    y = doc.lines(wrap(product["job"], width, 13.5), NEDGE, y + 58, 13.5, 20.5, fill=TEXT_2)

    # Vertical rail: one row a step, taller where a step needs a second line.
    legend(doc, product["workflow"], NEDGE, y + 44, size=9.5)
    ry = y + 60
    pw = NW - 2 * NIN
    nx = NIN + 58
    text_x = nx + 22
    tag = "AUTHORITY"
    tw = measure(tag, 8, wght=640, wdth=118, track=0.1)
    tag_x = NIN + pw - 14 - tw - 10
    titles = [wrap(step, (tag_x - 12 if i == product["gate"] else NW - NEDGE) - text_x, 13.5, wght=600, wdth=104)
              for i, step in enumerate(product["steps"])]
    heights = [42 + 18 * (len(lines) - 1) for lines in titles]
    rh = sum(heights) + 8
    inset(doc, NIN, ry, pw, rh)
    doc.defs.append(
        '<linearGradient id="gatewash" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{SIGNAL}" stop-opacity=".1"/><stop offset=".8" stop-color="{SIGNAL}" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="lead" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{SIGNAL}"/><stop offset="1" stop-color="{SEAM_LIT}"/></linearGradient>'
    )
    tops = [ry + 4 + sum(heights[:i]) for i in range(len(heights))]
    centers = [t + h / 2 for t, h in zip(tops, heights)]
    gate = product["gate"]
    doc.add(f'<rect x="{NIN + 1}" y="{tops[gate]}" width="{pw - 2}" height="{heights[gate]}" fill="url(#gatewash)"/>',
            f'<path d="M{nx + .5} {centers[0]}V{centers[1]}" stroke="url(#lead)"/>',
            f'<path d="M{nx + .5} {centers[1]}V{centers[-1]}" stroke="{SEAM_LIT}"/>')
    for i, lines in enumerate(titles):
        cy = centers[i]
        if i:
            hline(doc, NIN + 1, NIN + pw - 1, tops[i] - 1, SEAM)
        doc.text(f"{i + 1:02d}", NEDGE, cy + 3.5, 10, face="mono", wdth=88, fill=TEXT_3)
        if i == gate:
            doc.add(f'<rect x="{nx - 9.5}" y="{cy - 6}" width="21" height="12" rx="3" fill="{SIGNAL}" fill-opacity=".16"/>'
                    f'<rect x="{nx - 8}" y="{cy - 2}" width="17" height="4" rx="2" fill="{SIGNAL}"/>')
            doc.add(f'<rect x="{tag_x + .5:.1f}" y="{cy - 8.5}" width="{tw + 10:.1f}" height="16" rx="3" fill="none" stroke="{SIGNAL}" stroke-opacity=".5"/>')
            doc.text(tag, tag_x + 5, cy + 2.5, 8, wght=640, wdth=118, track=0.1, fill=SIGNAL)
        elif i == 0:
            doc.add(f'<circle cx="{nx + .5}" cy="{cy}" r="9" fill="{SIGNAL}" fill-opacity=".14"/><circle cx="{nx + .5}" cy="{cy}" r="5.5" fill="{SIGNAL}"/>')
        else:
            doc.add(f'<circle cx="{nx + .5}" cy="{cy}" r="5" fill="{GROUND}" stroke="{SIGNAL}" stroke-width="1.5"/>')
        doc.lines(lines, text_x, cy + 4.5 - 9 * (len(lines) - 1), 13.5, 18, wght=600, wdth=104)
    y = ry + rh + 34
    caps = product["capabilities"]
    for i, cap in enumerate(caps):
        yy = y + 23 * i
        doc.add(f'<path d="M{NEDGE + .5} {yy - 10}v13" stroke="{SEAM_LIT}"/>')
        doc.text(cap, NEDGE + 10, yy, 12.5, fill=TEXT_2)
    doc.h = y + 23 * (len(caps) - 1) + 30

    # Notes (PRODUCT_NOTES): one ruled row each, its label above its text.
    notes = PRODUCT_NOTES.get(product["slug"], [])
    if notes:
        ty = doc.h + 4
        pw = NW - 2 * NIN
        rows = [(label, wrap(text, NW - 2 * NEDGE, 13.5)) for label, text in notes]
        heights = [62 + 20.5 * (len(lines) - 1) for _, lines in rows]
        inset(doc, NIN, ty, pw, sum(heights))
        row_top = ty
        for k, ((label, lines), h) in enumerate(zip(rows, heights)):
            if k:
                hline(doc, NIN + 1, NIN + pw - 1, row_top - 1)
            legend(doc, label, NEDGE, row_top + 24, size=9)
            doc.lines(lines, NEDGE, row_top + 46, 13.5, 20.5, fill=TEXT_2)
            row_top += h
        doc.h = ty + sum(heights) + 20
    finish(doc)
    doc.save(f"{product['slug']}-narrow.svg")


def start_narrow():
    doc = Doc(NW, 0, "How to start with each ApexAi product", start_desc())
    y = section_head(doc, "start", y=42, edge=NEDGE, size=24, body=13.5)
    pw = NW - 2 * NIN
    ty = y + 30
    under = len(doc.body)
    y = ty
    for k, product in enumerate(PRODUCTS):
        if k:
            hline(doc, NIN + 1, NIN + pw - 1, y)
        tag_w = code_tag(doc, product["code"], NEDGE, y + 19)
        doc.text(product["name"], NEDGE + tag_w + 10, y + 34, 17, wght=600, wdth=114, track=-0.015)
        legend(doc, GET_STARTED_EYEBROW[product["slug"]], NEDGE, y + 62, size=9)
        y = doc.lines(wrap(GET_STARTED[product["slug"]], NW - 2 * NEDGE, 14), NEDGE, y + 84, 14, 21, fill=TEXT) + 22
    panel = Doc(NW, 0, "")
    inset(panel, NIN, ty, pw, y - ty)
    doc.body[under:under] = panel.body
    link_hint(doc, "apexaiofficial.com/shop", NW - NEDGE, y + 32, size=10)
    doc.h = y + 54
    finish(doc)
    doc.save("start-narrow.svg")


def main():
    OUT.mkdir(exist_ok=True)
    hero()
    widths = [
        button("website", "Visit apexaiofficial.com", primary=True),
        button("updates", "Follow updates on Telegram", primary=False),
        button("facebook", "Facebook", primary=False),
        button("custom", "Request a custom build", primary=False),
    ]
    # The README sets each button 42px high, with a space between: the row fits GitHub's ~846px column.
    assert sum(widths) + 4 * (len(widths) - 1) < 846, "the button row wraps on github.com"
    for product in PRODUCTS:
        product_plate(product)
    start_plate()
    apexsdk_head()
    h = kit_height()
    for kit in LIBRARIES:
        kit_card(kit, h)
    index_card("all-libraries", "All code libraries", "Every ApexAi code library on apexaiofficial.com/apexsdk.",
               ["What each library holds and how it installs,", "on apexaiofficial.com/apexsdk."], h)
    plugins_head()
    for kit in PLUGINS:
        kit_card(kit, h)
    index_card("all-plugins", "All agent plugins", "Every ApexAi agent plugin on apexaiofficial.com/plugins.",
               ["Each plugin's install command, license, and", "guides, on apexaiofficial.com/plugins."], h)
    open_source_head()
    for repo in REPOS:
        repo_card(*repo)
    all_repos_card()
    footer()

    hero_narrow()
    for product in PRODUCTS:
        product_narrow(product)
    start_narrow()
    apexsdk_head(narrow=True)
    plugins_head(narrow=True)
    open_source_head(narrow=True)
    footer(narrow=True)

    # Every asset is generated here, so anything this run did not write is left over from an older build.
    for stale in sorted(path for path in OUT.glob("*.svg") if path.name not in WRITTEN):
        stale.unlink()
        print(f"assets/{stale.name}  removed")


if __name__ == "__main__":
    main()
