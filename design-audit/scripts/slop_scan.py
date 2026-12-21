#!/usr/bin/env python3
"""slop_scan: deterministic scan for AI-default UI tells and ship-readiness gaps.

Usage:
  slop_scan.py [PATH ...] [--json] [--fail-on error|warn|info|never] [--config FILE]

Scans markup (tsx/jsx/vue/svelte/html/astro/mdx), styles (css/scss/...) and
script files under each PATH (default: current directory). Prints findings grouped
by rule, each rule with one fix hint. Every finding is a lead to verify in context,
not a verdict.

Suppress a line with a comment containing `slop-ignore` (all rules) or
`slop-ignore: rule-a, rule-b`, on the same line or the line above.

Optional `.slopscan.json` in the first PATH (or --config):
  {
    "exclude": ["src/legacy/**"],
    "disable": ["viewport-100vh"],
    "intent": {"ai-purple": "Brand purple since 2019, see DESIGN.md"}
  }
`intent` disables a rule and records why, so the decision is visible in the report.

Exit codes: 0 = nothing at or above --fail-on, 1 = findings, 2 = usage error.
"""
from __future__ import annotations

import argparse
import colorsys
import datetime
import fnmatch
import json
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

MARKUP = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".htm", ".astro", ".mdx"}
STYLE = {".css", ".scss", ".sass", ".less", ".pcss", ".styl"}
SCRIPT = {".ts", ".js", ".mjs", ".cjs"}
ALL = MARKUP | STYLE | SCRIPT

SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", ".next", "out", "coverage", ".turbo",
    ".vercel", ".svelte-kit", ".nuxt", ".output", "vendor", "storybook-static",
    "target", "__pycache__", ".venv", "venv", ".cache", ".parcel-cache",
}
MAX_BYTES = 1_000_000
SEVERITY_RANK = {"info": 0, "warn": 1, "error": 2}
COMMENT_LINE = re.compile(r"^\s*(//|/\*|\*|<!--|\{/\*)")
IGNORE_RE = re.compile(r"slop-ignore(?::\s*([\w\-, ]+))?")

# ---------------------------------------------------------------- colour helpers

def _hex_hs(value: str) -> Optional[tuple[float, float]]:
    v = value.lstrip("#")
    if len(v) in (3, 4):
        v = "".join(c * 2 for c in v[:3])
    elif len(v) in (6, 8):
        v = v[:6]
    else:
        return None
    try:
        r, g, b = (int(v[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except ValueError:
        return None
    h, _l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s


def colour_hue(value: str) -> Optional[tuple[str, float, float]]:
    """Return (space, hue, saturation-ish 0..1) for hex, hsl, bare HSL triplet or oklch."""
    value = value.strip()
    m = re.search(r"#[0-9a-fA-F]{3,8}\b", value)
    if m:
        hs = _hex_hs(m.group(0))
        return ("hsl", hs[0], hs[1]) if hs else None
    m = re.search(r"oklch\(\s*([\d.]+%?)\s+([\d.]+)\s+([\d.]+)", value)
    if m:
        return "oklch", float(m.group(3)), min(float(m.group(2)) / 0.25, 1.0)
    m = re.search(r"(?:hsla?\()?\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%", value)
    if m:
        return "hsl", float(m.group(1)), float(m.group(2)) / 100
    return None


def is_violet(value: str) -> bool:
    c = colour_hue(value)
    if not c:
        return False
    space, hue, sat = c
    lo, hi = (265, 315) if space == "oklch" else (232, 295)
    return lo <= hue <= hi and sat >= 0.35


def is_sage(value: str) -> bool:
    c = colour_hue(value)
    if not c:
        return False
    space, hue, sat = c
    lo, hi = (125, 175) if space == "oklch" else (90, 170)
    return lo <= hue <= hi and 0.12 <= sat <= 0.75


# ---------------------------------------------------------------- rule model

@dataclass
class Rule:
    id: str
    severity: str
    exts: set
    message: str
    fix: str
    pattern: Optional[re.Pattern] = None
    check: Optional[Callable[[str], bool]] = None
    whole_file: bool = False  # pattern runs over the whole file (multi-line tags)
    skip_comments: bool = True


@dataclass
class Finding:
    rule: str
    severity: str
    file: str
    line: int
    excerpt: str


@dataclass
class Stats:
    files: int = 0
    counts: dict = field(default_factory=dict)
    radius: dict = field(default_factory=lambda: {"small": 0, "large": 0})
    fonts: set = field(default_factory=set)
    arbitrary: dict = field(default_factory=dict)
    arbitrary_files: set = field(default_factory=set)
    cream_bg: list = field(default_factory=list)
    serif_display: list = field(default_factory=list)
    sage_primary: list = field(default_factory=list)
    violet_primary: list = field(default_factory=list)
    shadcn_base: Optional[str] = None
    shadcn_default_tokens: list = field(default_factory=list)


EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U0001F600-\U0001F64F✨⚡✅❌⭐"
    "❗❓⌛⏰⏳☕♻⚠⛔✋✌❤]"
)
_SYM = "[→←↗↘✓✔✗✘✕✖★☆»]"
# Only a symbol at the edge of rendered text, next to a tag ("Get started →</a>", "<li>✓ Fast"),
# not arrows inside template strings, data or sentences.
SYMBOL_ICON = re.compile(r">[^<>{}]{0,40}\s" + _SYM + r"\s*</|>\s*" + _SYM + r"\s+[^<>{}]{1,60}</")


def _glow(line: str) -> bool:
    if re.search(r"\b(?:drop-)?shadow-\[0_0_\d", line):
        return True
    m = re.search(r"(?:box|text)-shadow\s*:\s*0(?:px)?\s+0(?:px)?\s+(\d+)px[^;]*", line)
    if not m or int(m.group(1)) < 8:
        return False
    rgb = re.search(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", m.group(0))
    if rgb:
        r, g, b = (int(x) for x in rgb.groups())
        return max(r, g, b) - min(r, g, b) > 60
    c = colour_hue(m.group(0))
    return bool(c and c[2] > 0.4)


NEUTRAL = r"(?:zinc|gray|grey|slate|neutral|stone|white|black|border|muted|input|transparent|current|base|fg)"


def _side_accent(line: str) -> bool:
    """Thick (>=3px) side stripe, or a 2px stripe in a saturated colour. Grey thread lines pass."""
    if "<blockquote" in line:
        return False
    if re.search(r"border-(?:left|inline-start)\s*:\s*[3-9]px\s+solid", line):
        return True
    m = re.search(r"\bborder-[ls]-(\d|\[\d+px\])(?=[\s\"'`]|$)", line)
    if not m:
        return False
    width = int(re.sub(r"\D", "", m.group(1)))
    if width >= 3:
        return True
    return width == 2 and re.search(
        r"\bborder-(?!" + NEUTRAL + r"\b)(?![lrtbsexy]-)(?!\d)[a-z]+(?:-\d{2,3})?\b", line) is not None


def _eyebrow(line: str) -> bool:
    return (
        re.search(r"\buppercase\b", line) is not None
        and re.search(r"\btracking-(?:wide|wider|widest|\[0?\.\d+em\])\b", line) is not None
        and re.search(r"\btext-(?:xs|\[1[0-2]px\]|\[0?\.[67]\d*rem\])\b", line) is not None
    )


def _outline_without_focus(line: str) -> bool:
    return "outline-none" in line and not re.search(r"focus(?:-visible|-within)?:", line)


BUZZ = (
    r"unlock the (?:power|potential)|elevate your|seamless(?:ly)?|supercharge|unleash|"
    r"next[- ]gen(?:eration)?|game[- ]chang(?:er|ing)|revolutioni[sz]e|transform your|"
    r"reimagined|effortless(?:ly)?|all[- ]in[- ]one|cutting[- ]edge|empower(?:s|ing)? (?:you|teams)|"
    r"delve into|in today's fast[- ]paced|take your .{1,20} to the next level|built for the future"
)

RULES: list[Rule] = [
    Rule("emoji-in-ui", "error", MARKUP,
         "Emoji used in UI markup.",
         "Use an SVG icon that inherits currentColor (aria-hidden when beside text), or no icon. "
         "Emoji belongs only inside real user content.",
         pattern=EMOJI),
    Rule("symbol-as-icon", "warn", MARKUP,
         "Unicode arrow/check/star standing in for an icon.",
         "Render an SVG icon from the project's icon set; keep the text label plain (\"Get started\", not \"Get started →\").",
         pattern=SYMBOL_ICON),
    Rule("gradient-text", "warn", MARKUP | STYLE,
         "Gradient-filled text.",
         "Use a solid brand or foreground colour for headings. If one gradient is a real brand decision, record it in the design contract.",
         pattern=re.compile(r"bg-clip-text|background-clip\s*:\s*text|text-fill-color\s*:\s*transparent")),
    Rule("purple-blue-gradient", "warn", MARKUP | STYLE,
         "Purple-to-blue/pink gradient, the oldest AI default.",
         "Use a solid fill. Allow at most one restrained gradient with analogous stops, from the contract's palette.",
         check=lambda l: bool(
             re.search(r"from-(?:purple|violet|indigo|fuchsia)-\d{2,3}\b.*?\b(?:via|to)-(?:blue|indigo|pink|cyan|sky|fuchsia|purple|violet)-\d{2,3}", l)
             or (re.search(r"(?:linear|radial|conic)-gradient\(", l) and any(is_violet(h) for h in re.findall(r"#[0-9a-fA-F]{6}\b", l))))),
    Rule("ai-purple", "info", MARKUP,
         "Indigo/violet/purple utility colour.",
         "If purple is not a recorded brand decision, move to the contract's primary token.",
         pattern=re.compile(r"\b(?:bg|text|border|ring|from|to|via|outline|fill|stroke|shadow|decoration)-(?:indigo|violet|purple)-[4-7]00\b")),
    Rule("neon-glow", "warn", MARKUP | STYLE,
         "Coloured zero-offset glow shadow.",
         "Separate surfaces with contrast and spacing. Keep glow only if the contract calls for it.",
         check=_glow),
    Rule("side-accent-border", "warn", MARKUP | STYLE,
         "Thick single-side accent border on a block.",
         "Drop the side stripe; show emphasis with type weight, a surface step, or an icon. Fine for real blockquotes/callouts if the contract defines them.",
         check=_side_accent),
    Rule("eyebrow-label", "info", MARKUP,
         "Tiny uppercase wide-tracked label (eyebrow) above a heading.",
         "Keep eyebrows only where they carry information; the heading itself should lead.",
         check=_eyebrow),
    Rule("hero-pill-badge", "warn", MARKUP,
         "Pill badge with launch copy (\"New\", \"Introducing\", \"Now with AI\").",
         "Lead with the headline. Put real release news in a changelog link with a specific date or version.",
         pattern=re.compile(r"rounded-full[^>]{0,200}>\s*(?:<[^>]{0,200}>\s*){0,3}[^<]{0,6}\b(?:Introducing|Now with|Announcing|New\b|Just (?:launched|shipped)|Now in beta)", re.S),
         whole_file=True),
    Rule("hover-scale", "warn", MARKUP,
         "Scale-up on hover.",
         "Use a colour/opacity/shadow change for hover feedback; keep transforms for direct manipulation.",
         pattern=re.compile(r"\b(?:group-)?hover:scale-(?:10[2-9]|1[1-9]\d|\[1\.\d+\])\b|whileHover=\{\{\s*scale:\s*1\.\d")),
    Rule("fade-in-boilerplate", "info", MARKUP,
         "Entrance animation boilerplate.",
         "Animate only what communicates state or guides attention; respect prefers-reduced-motion.",
         pattern=re.compile(r"initial=\{\{\s*opacity:\s*0\s*,\s*[xy]:|\bwhileInView\b|data-aos=")),
    Rule("raw-color", "info", MARKUP,
         "Raw colour literal in component markup.",
         "Reference a theme token (CSS variable or Tailwind theme colour).",
         pattern=re.compile(r"(?:color|background(?:Color)?|borderColor|fill|stroke)\s*:\s*['\"](?:#[0-9a-fA-F]{3,8}|rgba?\()")),
    Rule("dead-link", "warn", MARKUP,
         "Link that goes nowhere.",
         "Point it at a real route, render a <button> for actions, or remove it.",
         pattern=re.compile(r"href=(?:\"#\"|'#'|\{\s*[\"']#[\"']\s*\}|\"\"|\"javascript:)")),
    Rule("default-title", "error", MARKUP | SCRIPT,
         "Scaffold default page title/description.",
         "Write the product's real title and meta description.",
         pattern=re.compile(r"<title>\s*(?:Vite \+ React(?: \+ TS)?|Vite App|React App|Create Next App|Vite \+ Vue|Vite \+ Svelte|SvelteKit app)\s*</title>|title\s*:\s*[\"']Create Next App[\"']|Generated by create next app", re.I)),
    Rule("default-favicon", "warn", MARKUP,
         "Scaffold default favicon.",
         "Ship the product's own favicon.",
         pattern=re.compile(r"href=[\"']/vite\.svg[\"']")),
    Rule("placeholder-asset", "error", MARKUP | STYLE | SCRIPT,
         "Placeholder or random-image service.",
         "Use a real asset that exists in the repo, an inline SVG, or an initials fallback.",
         pattern=re.compile(r"[\"'(]/?(?:images/|img/)?placeholder\.(?:svg|png|jpe?g|webp)|picsum\.photos|via\.placeholder\.com|placehold\.co|placekitten|source\.unsplash\.com|dummyimage\.com")),
    Rule("filler-copy", "error", MARKUP,
         "Filler copy.",
         "Write real, domain-specific copy.",
         pattern=re.compile(r"lorem ipsum|dolor sit amet|\bFeature [1-6]\b|Title goes here|Sample (?:description|text)|Your (?:tagline|headline|title) here", re.I)),
    Rule("buzzword-copy", "warn", MARKUP,
         "Generic marketing phrase.",
         "Say concretely what the product does, with a real number or example.",
         pattern=re.compile(BUZZ, re.I)),
    Rule("fake-social-proof", "warn", MARKUP | SCRIPT,
         "Stock social proof or stock persona.",
         "Use real customers/numbers, or leave the section out until they exist.",
         pattern=re.compile(r"Trusted by (?:over )?[\d,.]+\s*[kKmM]?\+?|\b\d{1,3}x faster\b|99\.9+% uptime|\b(?:Sarah Chen|John Doe|Jane Doe|Jane Smith|Alex Johnson|Acme(?: Inc| Corp)?|TechCorp)\b")),
    Rule("div-onclick", "error", MARKUP,
         "Click handler on a non-interactive element.",
         "Use <button type=\"button\"> for actions and <a href> for navigation.",
         pattern=re.compile(r"<(?:div|span|li|td|tr|img|section|article)\b[^>]*?\s(?:onClick|on:click|@click)=", re.S),
         whole_file=True),
    Rule("img-no-alt", "error", MARKUP,
         "Image without alt.",
         "Add alt text, or alt=\"\" for decorative images.",
         pattern=re.compile(r"<(?:img|Image)\b(?:(?!\balt=)[^>])*?/?>", re.S),
         whole_file=True),
    Rule("outline-no-focus", "warn", MARKUP,
         "outline-none without a focus style on the same element.",
         "Pair it with focus-visible:ring-*, or confirm a wrapper shows focus (focus-within:).",
         check=_outline_without_focus),
    Rule("native-alert", "warn", MARKUP | SCRIPT,
         "Native alert() used as UI.",
         "Show inline feedback or a toast from the design system.",
         pattern=re.compile(r"(?<![\w.])(?:window\.)?alert\(")),
    Rule("viewport-100vh", "info", MARKUP | STYLE,
         "100vh / h-screen height.",
         "Prefer min-h-dvh / 100dvh so mobile browser bars do not shift the layout.",
         pattern=re.compile(r"\b(?:min-)?h-screen\b|\b100vh\b")),
    Rule("stale-year", "info", MARKUP,
         "Hard-coded copyright year.",
         "Render the year from the date, or drop it.",
         check=lambda l: any(int(y) != datetime.date.today().year
                             for y in re.findall(r"(?:©|&copy;|\(c\)|Copyright)\s*(20\d\d)\b", l))),
]

# Counted per project to judge patterns, not single lines.
PROJECT_PATTERNS = {
    "arbitrary": re.compile(r"\b[a-z][a-z-]*-\[(?:\d+(?:\.\d+)?px|#[0-9a-fA-F]{3,8})\]|\bz-\[\d{3,}\]"),
    "grid3": re.compile(r"(?:^|[\s\"'`])(?:sm:|md:|lg:|xl:)?grid-cols-3\b"),
    "radius_large": re.compile(r"\brounded-(?:2xl|3xl|full)\b"),
    "radius_small": re.compile(r"\brounded(?:-(?:none|sm|md|lg|xl))?(?=[\s\"'`]|$)"),
    "cream_bg": re.compile(r"#(?:faf8f5|f5f1e8|f3eee3|fdfbf7|f7f3ec|faf7f2|f8f5ef|fbf8f3|f5f0e8|fffbf5|f4efe6)\b|\bbg-(?:stone|amber|orange)-(?:50|100)\b", re.I),
    "serif_display": re.compile(r"Instrument[ _]Serif|Fraunces|Playfair[ _]Display|Cormorant|DM[ _]Serif|Spectral|Newsreader|EB[ _]Garamond"),
}
PRIMARY_VAR = re.compile(r"--(?:color-)?(?:primary|brand)\s*:\s*([^;]+);")
FONT_SOURCES = [
    re.compile(r"font-family\s*:\s*([^;}{]+)"),
    re.compile(r"--font-(?:sans|serif|display|heading|body)\s*:\s*([^;]+)"),
    re.compile(r"import\s*\{([^}]+)\}\s*from\s*[\"']next/font/google[\"']"),
    re.compile(r"@fontsource(?:-variable)?/([a-z0-9-]+)"),
    re.compile(r"fonts\.googleapis\.com/css2?\?family=([A-Za-z+]+)"),
    re.compile(r"fontFamily\s*:\s*\{[^}]*?(?:sans|display|heading)\s*:\s*\[([^\]]+)\]", re.S),
]
DEFAULT_FONTS = {"inter", "geist", "roboto", "arial", "helvetica", "system-ui", "-apple-system",
                 "blinkmacsystemfont", "segoe ui", "sans-serif", "ui-sans-serif", "helvetica neue",
                 "geist sans", "geist mono", "ui-monospace", "monospace", "serif", "ui-serif",
                 "apple color emoji", "segoe ui emoji", "segoe ui symbol", "noto color emoji",
                 "var(--font-sans)", "var(--font-geist-sans)", "var(--font-inter)", "inherit"}
SHADCN_DEFAULTS = re.compile(
    r"--radius\s*:\s*0\.(?:625|5)rem|--primary\s*:\s*(?:oklch\(0\.205 0 0\)|222\.2 47\.4% 11\.2%|240 5\.9% 10%|0 0% 9%)")


# ---------------------------------------------------------------- scanning

def load_config(root: str, path: Optional[str]) -> dict:
    cfg_path = path or os.path.join(root if os.path.isdir(root) else os.path.dirname(root), ".slopscan.json")
    if not os.path.isfile(cfg_path):
        return {}
    with open(cfg_path, encoding="utf-8") as fh:
        return json.load(fh)


def iter_files(paths: list[str], exclude: list[str]):
    for base in paths:
        if os.path.isfile(base):
            yield base, os.path.basename(base)
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
            for name in filenames:
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, base)
                ext = os.path.splitext(name)[1].lower()
                if name == "components.json":
                    yield full, rel
                    continue
                if ext not in ALL or ".min." in name or name.endswith(".d.ts"):
                    continue
                if any(fnmatch.fnmatch(rel, pat) for pat in exclude):
                    continue
                yield full, rel


def ignored(lines: list[str], idx: int, rule_id: str) -> bool:
    # Same line, or a comment-only line directly above.
    for j in (idx, idx - 1):
        if 0 <= j < len(lines):
            if j != idx and not COMMENT_LINE.match(lines[j]):
                continue
            m = IGNORE_RE.search(lines[j])
            if m and (not m.group(1) or rule_id in [r.strip() for r in m.group(1).split(",")]):
                return True
    return False


def scan_file(full: str, rel: str, rules: list[Rule], stats: Stats, findings: list[Finding]) -> None:
    try:
        if os.path.getsize(full) > MAX_BYTES:
            return
        with open(full, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return
    stats.files += 1
    if os.path.basename(full) == "components.json":
        m = re.search(r'"baseColor"\s*:\s*"(\w+)"', text)
        if m:
            stats.shadcn_base = m.group(1)
        return
    ext = os.path.splitext(full)[1].lower()
    lines = text.splitlines()

    for rule in rules:
        if ext not in rule.exts:
            continue
        if rule.whole_file:
            for m in rule.pattern.finditer(text):
                idx = text.count("\n", 0, m.start())
                if COMMENT_LINE.match(lines[idx]):
                    continue
                if not ignored(lines, idx, rule.id):
                    findings.append(Finding(rule.id, rule.severity, rel, idx + 1, lines[idx].strip()[:140]))
            continue
        for idx, line in enumerate(lines):
            if rule.skip_comments and COMMENT_LINE.match(line):
                continue
            hit = rule.check(line) if rule.check else bool(rule.pattern.search(line))
            if hit and not ignored(lines, idx, rule.id):
                findings.append(Finding(rule.id, rule.severity, rel, idx + 1, line.strip()[:140]))

    for idx, line in enumerate(lines):
        if COMMENT_LINE.match(line):
            continue
        loc = f"{rel}:{idx + 1}"
        if ext in MARKUP:
            for tok in PROJECT_PATTERNS["arbitrary"].findall(line):
                stats.arbitrary[tok] = stats.arbitrary.get(tok, 0) + 1
                stats.arbitrary_files.add(rel)
        if ext in MARKUP and PROJECT_PATTERNS["grid3"].search(line):
            stats.counts["grid3"] = stats.counts.get("grid3", 0) + 1
        if ext in MARKUP:
            stats.radius["large"] += len(PROJECT_PATTERNS["radius_large"].findall(line))
            stats.radius["small"] += len(PROJECT_PATTERNS["radius_small"].findall(line))
        if ext in STYLE or ext in MARKUP:
            if PROJECT_PATTERNS["cream_bg"].search(line) and re.search(r"body|html|main|:root|background|bg-", line):
                stats.cream_bg.append(loc)
        if PROJECT_PATTERNS["serif_display"].search(line):
            stats.serif_display.append(loc)
        for m in PRIMARY_VAR.finditer(line):
            if is_violet(m.group(1)):
                stats.violet_primary.append(loc)
            if is_sage(m.group(1)):
                stats.sage_primary.append(loc)
        if SHADCN_DEFAULTS.search(line):
            stats.shadcn_default_tokens.append(loc)
    for src in FONT_SOURCES:
        for m in src.finditer(text):
            for part in re.split(r"[,\n]", m.group(1)):
                name = part.strip().strip("'\"").replace("+", " ").replace("_", " ").strip().lower()
                if name and not name.startswith("var(") and len(name) < 40:
                    stats.fonts.add(name)


def project_findings(stats: Stats, rules_on: set) -> list[Finding]:
    out: list[Finding] = []

    def add(rule: str, sev: str, where: str, msg: str):
        if rule in rules_on:
            out.append(Finding(rule, sev, where, 0, msg))

    tasteful = [n for n, hit in (("cream background", stats.cream_bg), ("serif display font", stats.serif_display),
                                 ("sage/forest primary", stats.sage_primary)) if hit]
    if len(tasteful) >= 2:
        where = (stats.cream_bg + stats.serif_display + stats.sage_primary)[0]
        add("tasteful-default", "warn", where, " + ".join(tasteful))
    if stats.violet_primary:
        add("ai-purple-primary", "warn", stats.violet_primary[0], "primary/brand token is indigo/violet")
    real_fonts = {f for f in stats.fonts if f not in DEFAULT_FONTS}
    if stats.fonts and not real_fonts:
        add("default-font", "warn", "(project)", "only default faces found: " + ", ".join(sorted(stats.fonts)))
    elif not stats.fonts and stats.files:
        add("default-font", "info", "(project)", "no font choice found; the stack default is in use")
    if stats.shadcn_base and stats.shadcn_default_tokens:
        add("shadcn-untouched", "warn", stats.shadcn_default_tokens[0],
            f"components.json baseColor={stats.shadcn_base} and theme tokens still at generator defaults")
    if stats.counts.get("grid3", 0) >= 2:
        add("card-grid-skeleton", "info", "(project)", f"{stats.counts['grid3']} three-column grids")
    if stats.arbitrary:
        top = sorted(stats.arbitrary.items(), key=lambda kv: -kv[1])[:8]
        n = sum(stats.arbitrary.values())
        add("arbitrary-values", "warn" if n >= 30 else "info", "(project)",
            f"{n} arbitrary values in {len(stats.arbitrary_files)} files; most used: "
            + ", ".join(f"{k} x{v}" for k, v in top))
    total_r = stats.radius["large"] + stats.radius["small"]
    if total_r >= 10 and stats.radius["large"] / total_r > 0.6:
        add("uniform-large-radius", "info", "(project)",
            f"{stats.radius['large']}/{total_r} radius utilities are 2xl/3xl/full")
    return out


PROJECT_RULES = {
    "tasteful-default": ("The 'tasteful default' cluster: cream page + serif display + sage/forest accent.",
                          "Anchor the look to the brand or a named reference; record a real decision in the contract."),
    "ai-purple-primary": ("Primary/brand token sits in the indigo-violet band.",
                          "Choose a primary from the brand; if purple is the brand, record it under `intent`."),
    "default-font": ("Type is the stack default (Inter/Geist/Roboto/system).",
                     "Pick a typeface for a reason and pair display with body; record it in the contract."),
    "shadcn-untouched": ("shadcn theme left at generator defaults.",
                         "Set primary, neutral ramp, radius and spacing before building screens."),
    "card-grid-skeleton": ("Repeated three-column card grids.",
                           "Vary section layouts; show the product (screenshot, list, table) over icon cards."),
    "arbitrary-values": ("Arbitrary Tailwind values instead of theme tokens.",
                         "Turn the most repeated values into theme tokens; a value used dozens of times is an unnamed token."),
    "uniform-large-radius": ("Nearly every radius is large or pill.",
                             "Define a radius scale and apply it by component role."),
}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["error", "warn", "info", "never"], default="error")
    ap.add_argument("--config")
    ap.add_argument("--max-per-rule", type=int, default=15)
    args = ap.parse_args(argv)

    for p in args.paths:
        if not os.path.exists(p):
            print(f"slop_scan: no such path: {p}", file=sys.stderr)
            return 2
    cfg = load_config(args.paths[0], args.config)
    intent = cfg.get("intent", {})
    disabled = set(cfg.get("disable", [])) | set(intent)
    rules = [r for r in RULES if r.id not in disabled]
    project_on = set(PROJECT_RULES) - disabled

    stats, findings = Stats(), []
    for full, rel in iter_files(args.paths, cfg.get("exclude", [])):
        scan_file(full, rel, rules, stats, findings)
    findings += project_findings(stats, project_on)

    meta = {r.id: (r.message, r.fix) for r in RULES}
    meta.update(PROJECT_RULES)
    order = sorted({f.rule for f in findings},
                   key=lambda rid: (-SEVERITY_RANK[next(f.severity for f in findings if f.rule == rid)], rid))
    by_sev = {s: sum(1 for f in findings if f.severity == s) for s in ("error", "warn", "info")}

    if args.json:
        print(json.dumps({
            "files": stats.files,
            "summary": by_sev,
            "accepted_by_contract": intent,
            "rules": {rid: {"message": meta[rid][0], "fix": meta[rid][1]} for rid in order},
            "findings": [f.__dict__ for f in findings],
        }, indent=2, ensure_ascii=False))
    else:
        print(f"slop_scan: {stats.files} files, {len(findings)} findings "
              f"({by_sev['error']} error, {by_sev['warn']} warn, {by_sev['info']} info)")
        for rid, why in intent.items():
            print(f"  accepted by contract: {rid}: {why}")
        for rid in order:
            group = [f for f in findings if f.rule == rid]
            print(f"\n[{group[0].severity}] {rid} ({len(group)}): {meta[rid][0]}")
            print(f"  fix: {meta[rid][1]}")
            for f in group[: args.max_per_rule]:
                loc = f"{f.file}:{f.line}" if f.line else f.file
                print(f"  {loc}  {f.excerpt}")
            if len(group) > args.max_per_rule:
                print(f"  ... {len(group) - args.max_per_rule} more")

    if args.fail_on == "never":
        return 0
    threshold = SEVERITY_RANK[args.fail_on]
    return 1 if any(SEVERITY_RANK[f.severity] >= threshold for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
