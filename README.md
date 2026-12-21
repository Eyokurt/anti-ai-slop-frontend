# Anti-AI-Slop Frontend Craftsmanship

![anti-ai-slop-frontend](.github/assets/og-image.png)

> Production-grade frontend and UI craftsmanship guidelines for AI coding assistants. Eliminates generic "AI slop" and enforces clean aesthetics, strict semantic HTML, complete 4-state components, SVG-only iconography, authentic copy, and modern CSS/Tailwind discipline.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Format: Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-success.svg)](SKILL.md)

---

## What is "AI Slop" in Frontend Code?

LLMs and AI coding assistants naturally gravitate toward predictable, generic frontend archetypes:
- **Neon purple/violet glowing drop shadows** on pitch-black surfaces
- **Indigo primaries and gradient text** straight from the framework's starter theme
- **The "tasteful" default**: cream backgrounds, a trendy serif and a sage or terracotta accent
- **The landing page skeleton**: pill badge, centered hero, three icon cards, "Most popular" pricing tier, FAQ, CTA band
- **Fabricated social proof**: *"Trusted by 10,000+ teams"*, invented testimonials and logo clouds
- **Starter-template leftovers**: `"Vite + React"` tab titles, default favicons, `href="#"` links, toggles that do nothing
- **Emoji spam** embedded directly into buttons, badges, and headers (`<button>🚀 Get Started</button>`, `<span>✨ New</span>`)
- **Hallucinated placeholder file paths** (`<img src="/placeholder.svg" />`, `src="/avatar.jpg"`)
- **Unsemantic div soup** with inaccessible `<div onClick={...}>` handlers
- **Happy-path blindness**: Omitting loading skeletons, empty zero-data states, and error recovery screens
- **AI marketing buzzwords**: *"Unlock the power of..."*, *"Elevate your experience"*, *"Seamless integration"*
- **Generic 3-card layouts** repeated on every section
- **Over-compensation**: Building hyper-dense sci-fi dashboards or textbook-style pages when pushed away from standard templates

This skill establishes balanced design and engineering standards to produce human-crafted, accessible, and resilient frontend interfaces.

---

## Core Principles & Directives

### 1. Aesthetic Intent First (Avoid Default Archetypes)
Before writing markup or CSS, settle an aesthetic direction from the product's brand, audience and references; if there is no brand and no reference, ask for one. These are examples of a described direction, not a menu:
- **Clean Grotesque / High-Density Utility**: Tight data tables, crisp monochromatic borders, neutral surfaces, functional monospace accents (e.g., developer tools, financial consoles).
- **Warm Humanist Editorial**: High-contrast headlines, generous whitespace, relaxed leading (e.g., publications, bespoke services). Beware the cream + serif (Instrument Serif, Fraunces, Playfair) + sage/terracotta cluster: it is now a recognized AI default.
- **Industrial Precision**: Deep neutral surfaces, technical line dividers, stark typography, restrained functional accents (e.g., hardware, manufacturing, logistics).
- **Vibrant Neo-Clean**: Soft pastel accents on pure white/neutral canvases, rounded geometry on a deliberate radius scale, punchy high-contrast typography (e.g., consumer fintech, modern SaaS).
- **Do Not Swap One Default for Another**: Before any UI code, record typeface, primary color, radius scale and spacing scale in one line each with a reason, and set them in the theme first.

### 2. Iconography & Emoji Boundaries
- **UI Chrome Zero-Emoji Rule**: Never place emojis (🚀, ✨, 🔥, ⚡, 🎉, 💡, ❌, ✅, 👉) inside buttons, status badges, section headings, table headers, toasts, or navigation links.
- **Unicode Glyphs Too**: `→`, `✓`, `✗`, `★` used as UI icons are replaced by SVG icons.
- **UGC Exemption**: Emojis are permitted inside actual user-submitted content (chat messages, reviews, comments).
- **Monochromatic Vector SVGs**: Use dedicated icon libraries (Lucide React, Heroicons, Phosphor, Radix, Tabler).
- **Color Inheritance**: Icons must inherit color via `currentColor` to harmonize with theme shifts.
- **Accessibility**: Decorative icons must have `aria-hidden="true"`; standalone icon buttons require `aria-label`.

### 3. Placeholder & Mock Asset Hygiene
- **No Hallucinated Paths**: Never link to non-existent local files.
- **Avoid Fragile External Domains**: Avoid unvetted external placeholder domains (`picsum.photos`, etc.) which fail under strict CSPs or ad-blockers. Use inline clean SVG illustrations or geometric background patterns.
- **Avatar Initials Fallback**: Always implement initials fallbacks (e.g., `<div className="size-8 rounded-full ...">EK</div>`) instead of raw broken `<img>` tags.
- **Form Placeholders**: Input placeholders are strictly for syntax/format hints (e.g., `alex@company.com`), never labels or instructions.
- **Zero Lorem Ipsum**: Write realistic, domain-specific copy matching the application context.
- **Consistent, Plausible Data**: Vary statuses and timestamps; keep numbers plausible and internally consistent (totals add up, not a `+12.5%` delta on every KPI card).
- **No Fabricated Social Proof**: No invented testimonials, user counts, uptime figures or logo clouds; use real proof or leave the section out.
- **Dashboard Skeleton**: Icon sidebar + four KPI cards + gradient area chart + "Recent activity" is a template too; start from the user's question.

### 4. Visual Philosophy & Surface Hierarchy
- **No Cliché Neon Gradients**: Avoid default dark mode surfaces dominated by saturated purple/violet glowing drop shadows.
- **No Default Purple Primary or Gradient Text**: No indigo/violet primary (`#6366f1`, hues ~255–280), no `bg-clip-text` gradient headings, no purple-to-blue hero gradients, no blurred-orb and masked-grid filler.
- **Theme shadcn/ui First**: Change `--primary`, `--radius` and the neutral base from their starter values before building components.
- **Grounded Base Palette**: Use off-blacks tuned to the brand rather than copied framework values (`#0f172a` is Tailwind `slate-900`), balanced neutrals, and at most **one** deliberate brand accent.
- **Subtle Surface Steps**: Separate elevation through subtle contrast steps rather than harsh 1px borders around every element.
- **WCAG Contrast Compliance**: Ensure text meets WCAG 2.1 AA standards (minimum 4.5:1 contrast for regular text; 3:1 for large headings/UI boundaries). Never pair low-contrast muted gray text with faint dark surfaces.
- **Viewport Stability**: Prefer `min-h-dvh` over `100vh` or `h-screen` to eliminate layout bouncing on mobile browser address bar shifts.
- **Typography Discipline**: Pair typography deliberately with the product archetype. Inter/Geist/system-ui and Instrument Serif/Fraunces/Playfair are both autopilot picks unless recorded as a decision. No reflexive italic or gradient word in headlines, no eyebrow label above every heading, no full stop on short headlines. Use `text-wrap: balance` on headlines, `text-wrap: pretty` on body copy, and `tabular-nums` on metric counters.

### 5. Semantic HTML, Accessibility & Interactive States
- **Strict Div-Button Ban**: Interactive elements must be semantic `<button type="button">` or `<a href="...">`.
- **Semantic Landmarks**: Structure pages using `<nav>`, `<header>`, `<main>`, `<aside>`, `<section>`, `<article>`, `<figure>`, and `<footer>`.
- **Interactive Control States**: Every interactive control must handle default, `:hover`, `:focus-visible` (visible ring indicator), `:active` (micro-feedback, e.g. `active:scale-95`), and `:disabled`.
- **Form Controls**: Explicit `<label htmlFor="...">` bindings, grouped `<fieldset>` blocks, and `aria-describedby` error associations.

### 6. Async Lifecycle States (Loading / Empty / Error / Success)
Every component that handles async data or operations must account for all four lifecycle states:
1. **Loading State**: Content-shaped skeleton loaders (`animate-pulse`) mirroring real content (no solitary center spinners).
2. **Empty State**: Friendly zero-data visual explaining what belongs here + actionable primary CTA.
3. **Error State**: Non-blocking inline error banner with an explicit retry button.
4. **Success State**: Clean data-rendered presentation free from transition layout shifts.

### 7. CSS & Tailwind Discipline
- **Token Consistency**: Stick strictly to design tokens (`w-80`, `text-muted-foreground`, `rounded-xl`). Avoid arbitrary pixel hacks like `w-[347px]`.
- **Z-Index Scale**: Maintain a clean, predictable layering hierarchy (`z-10`, `z-20`, `z-50`).
- **No Class Bloat**: Break 80+ character utility strings into small, focused subcomponents or compound styles.

### 8. Motion & Animation Restraint
- **Respect `prefers-reduced-motion`**: Always provide a reduced-motion fallback (`motion-reduce:transition-none motion-reduce:animate-none`).
- **Hardware Acceleration**: Only animate GPU-accelerated properties (`transform`, `opacity`). Never animate layout triggers (`width`, `height`, `margin`).
- **Snappy Micro-interactions**: Keep transitions short and snappy (150ms–250ms with `ease-out`). Avoid sluggish, floaty animations.
- **No Entrance Boilerplate**: The same `initial={{ opacity: 0, y: 20 }}` + `whileInView` block on every section is a fingerprint; animate only to mark state or draw attention.

### 9. Copywriting Authenticity (Anti-Buzzword Policy)
- Banned AI marketing clichés: *"Unlock the power of"*, *"Supercharge your workflow"*, *"Next-gen solution"*, *"Elevate your experience"*, *"Delve into"*, *"Game-changer"*, *"Transform your X"*, *"Your X, reimagined"*, *"Effortlessly"*, *"all-in-one"*.
- Banned rhythms: *"It's not X, it's Y"*, three-beat slogans (*"Fast. Simple. Secure."*), Title Case everywhere. Em dashes are contested, not a tell on their own.
- Replace buzzwords with clear, active, and concrete product capabilities.

### 10. Editorial Restraint & Anti-Overengineering
When avoiding generic templates, models often over-compensate. Follow these guidelines:
1. **Zero Dynamic Layout Shift (CLS)**: Reserve minimum heights (`min-h-*`) or CSS grid rows for dynamic containers so text variations never shift buttons or layout.
2. **Frameless Hierarchy**: Banish "border soup". Let headlines and actions sit directly on the page surface using whitespace and tonal steps.
3. **Audience-Centric Tone**: Match the emotional frequency of the demographic (do not turn a consumer app into an aerospace cockpit).
4. **Scope-Aware Metrics**: High data variance belongs in dashboards, not unrequested metric dumps on marketing pages.
5. **No Cheap Hover Zooms**: Prohibit `hover:scale-105` on image cards. Use tranquil static presentation or subtle opacity shifts.
6. **No Generic Category Pill Tabs**: Present collections through curated editorial showcases or horizontal rails instead of blog-style pill bars.
7. **Grid Uniformity Ban**: Avoid repetitive identical cards. Use asymmetric arrangements and featured hero cards.
8. **Card Simplicity**: Limit cards to at most 2 typographic roles (headline + short supporting sentence).
9. **Visual-First Economy**: Promotional pages are not user manuals. Limit sections to 1 primary headline and 1-2 punchy sentences.
10. **Zero Chapter Numbering**: Never prefix sections with textbook labels like `"Section 01"` or `"Chapter 2"`.

### 11. The Landing Page Skeleton
- The sequence centered hero → pill badge → two buttons → logo cloud → three icon cards → "How it works" 1-2-3 → three pricing tiers with "Most popular" → FAQ → CTA band → four-column footer is itself the tell. Order sections by what the product must prove and lead with the real product.
- Component tells: "Introducing / Now with AI" pill badges, cards with only a thick colored left border, one large radius and pill buttons everywhere, floating glass pill navbars, fake terminals with traffic-light dots, "All systems operational" dots with no status source.

### 12. Ship-Readiness
- Real `<title>`, favicon, meta description and OG image; no `href="#"`; every toggle, button and form works; no horizontal scroll on mobile and a working menu; no clipped text; one spacing scale; correct © year.

### 13. Not Tells (Do Not Over-Correct)
- Bento grids, dark mode itself, restrained glassmorphism, deliberate mesh or gradient backgrounds, and shadcn/Tailwind/Lucide as tools are fine. Replace defaults with decisions instead of stripping everything to grey.

---

## Installation & Usage

### Google Antigravity / Gemini CLI
Clone or copy this skill into your Antigravity skills directory:

```powershell
# Global skill directory
git clone https://github.com/Eyokurt/anti-ai-slop-frontend.git "$HOME\.gemini\config\skills\anti-ai-slop-frontend"
```

Or copy the `SKILL.md` directly into your workspace:
```bash
mkdir -p .gemini/skills/anti-ai-slop-frontend
cp SKILL.md .gemini/skills/anti-ai-slop-frontend/
```

### Claude Code
Add the skill to your project's `.claude/skills` directory:

```bash
mkdir -p .claude/skills/anti-ai-slop-frontend
cp SKILL.md .claude/skills/anti-ai-slop-frontend/SKILL.md
```

Or include a directive in your `CLAUDE.md`:
```markdown
Whenever writing frontend code or UI components, follow the anti-ai-slop-frontend craftsmanship rules in .claude/skills/anti-ai-slop-frontend/SKILL.md.
```

### Cursor & Windsurf
Add the rules from [`SKILL.md`](SKILL.md) to `.cursorrules` or `.windsurfrules`.

---

## Companion Skill: `design-audit`

`anti-ai-slop-frontend` guides the build; [`design-audit/`](design-audit/SKILL.md) checks the result. It:

1. Reads the project's design contract (`DESIGN.md`, theme tokens, design lint rules) and drafts one from the existing code when there is none.
2. Runs the project's own checks plus [`slop_scan.py`](design-audit/scripts/slop_scan.py), a dependency-free scanner for AI-default tells, drift from tokens and ship-readiness gaps.
3. Renders the screens at 375 / 768 / 1280 px and checks overflow, focus, states and reduced motion.
4. Reports verified findings with P0–P3 severity, file and line or screenshot evidence, and the lint and CI setup that would catch them next time.

The scanner runs on its own too:

```bash
python3 design-audit/scripts/slop_scan.py src --fail-on warn
```

Silence a line with a `slop-ignore` comment. Record deliberate choices in `.slopscan.json` under `intent` so they show up as accepted rather than as findings.

Install it next to the main skill:

```bash
cp -r design-audit .claude/skills/design-audit
```

---

## Pre-Flight Verification Checklist

Before presenting frontend code or declaring a UI task complete:

- [ ] **Decisions Recorded**: Are typeface, primary color, radius scale and spacing scale written down with reasons and set in the theme before components were built?
- [ ] **No Swapped Default**: Is the look free of both the old default (Inter, indigo/violet primary, purple gradients) and the new one (cream, trendy serif, sage or terracotta) unless recorded as a deliberate decision?
- [ ] **No Gradient Text**: Are headings and body copy free of `bg-clip-text text-transparent` gradients?
- [ ] **Themed Components**: Have shadcn/Tailwind tokens (`--primary`, `--radius`, neutrals) been changed from their starter values?
- [ ] **No Emojis in UI**: Are all buttons, badges, headers, and navigation links 100% free of Unicode emojis?
- [ ] **No Unicode Glyph Icons**: Are `→`, `✓`, `✗` and `★` in UI chrome replaced by SVG icons?
- [ ] **No Fabricated Proof**: Is the page free of invented testimonials, user counts, uptime figures and logos?
- [ ] **Consistent Data**: Do totals, percentages and chart values agree with each other?
- [ ] **Not the Skeleton**: Does the page order come from the product rather than the hero → three cards → pricing → FAQ → CTA sequence, and is it free of the component tells in Section 11?
- [ ] **No Broken Images**: Are all `<img>` tags pointing to verified URLs, inline SVGs, or initials fallbacks (no hallucinated paths)?
- [ ] **Semantic Buttons**: Are all clickable controls actual `<button>` or `<a>` tags (zero `<div onClick>`)?
- [ ] **Accessible Focus**: Can the interface be navigated with `Tab` and `Enter`/`Space` with clear `focus-visible` indicators?
- [ ] **Reduced Motion**: Are animations paired with `motion-reduce:transition-none`?
- [ ] **Contrast Compliant**: Does text meet WCAG 2.1 AA contrast requirements against its background?
- [ ] **Async Lifecycle Handled**: Did you account for Loading (Skeleton), Empty, Error (with retry), and Success states on data components?
- [ ] **Interactive States Covered**: Do interactive controls have distinct feedback for hover, focus-visible, active, and disabled?
- [ ] **No Dynamic Layout Shift**: Do dynamic text containers have reserved minimum heights to prevent surrounding jumps?
- [ ] **Frameless Hierarchy**: Is the layout free of unnecessary nested borders ("border soup")?
- [ ] **No Cheap Hover Zooms**: Are image cards free of `hover:scale-105` clichés?
- [ ] **No Section Numbering**: Are section titles free of textbook labels like "Section 01" or "Chapter 2"?
- [ ] **No Marketing Buzzwords**: Is the copy concise, authentic, and free of generic AI hype words and rhythms ("not X, it's Y", three-beat slogans, Title Case everywhere)?
- [ ] **Ship-Ready**: Are the title, favicon and meta/OG tags real, every link and control working, mobile free of horizontal scroll, and the © year correct?
- [ ] **No Over-Correction**: Was personality kept, with defaults replaced by decisions rather than everything stripped to grey?

---

## License

This project is licensed under the [MIT License](LICENSE).
