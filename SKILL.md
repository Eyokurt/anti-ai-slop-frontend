---
name: anti-ai-slop-frontend
description: Rules against generic AI-looking frontend: recorded design decisions instead of defaults, no emojis or Unicode glyphs in UI chrome, no default landing page skeleton or fabricated social proof, complete async states (loading/empty/error/success), interactive pseudo-states, semantic HTML, realistic mock data, ship-readiness, restrained editorial layouts. Use when building or reviewing UI code.
---

# Anti-AI-Slop Frontend Craftsmanship

## Overview
AI coding assistants naturally gravitate toward predictable, generic frontend archetypes: dark purple gradients, repetitive 3-column card grids, emoji spam in buttons and badges, hallucinated placeholder paths, and raw `div` tags with `onClick` handlers. When pushed away from these patterns, models often over-compensate by building hyper-dense sci-fi dashboards or academic theses, or they land on the next default: the cream background, trendy serif and sage or terracotta accent that now reads as "AI trying to look tasteful".

The common thread is not any single color or font but the absence of a decision. This skill establishes balanced design and engineering standards to produce human-crafted, accessible, and resilient frontend interfaces.

---

## 1. Aesthetic Intent First (Avoid Default Archetypes)

Before writing markup or CSS, settle an aesthetic direction from the product's actual brand, its audience, and any references the user supplied. **If there is no brand and no reference, ask for one before building** instead of picking a look on the user's behalf.

The directions below are examples of how a direction can be described, not a menu to pick from. Each has an autopilot version of its own; what matters is a direction you can justify for this specific product.
- **Clean Grotesque / High-Density Utility**: Tight data tables, crisp monochromatic borders, neutral surfaces, functional monospace accents (e.g., developer tools, financial consoles).
- **Warm Humanist Editorial**: High-contrast headlines, generous whitespace, relaxed leading (e.g., publications, lifestyle, bespoke services).
  - *Warning*: a cream or beige page, a serif display face (Instrument Serif, Fraunces, Playfair Display) and a sage, forest green or terracotta accent is now one of the most recognizable AI defaults. It is what models produce when asked to look "tasteful", and any two of the three together read as generated. Use this direction only when the brand really is warm editorial and the choice is recorded as a decision (see below), and even then move the palette and typefaces away from these specific values.
- **Industrial Precision**: Deep neutral surfaces, technical line dividers, stark typography, restrained functional accents (e.g., hardware, manufacturing, logistics).
- **Vibrant Neo-Clean**: Soft pastel accents on pure white/neutral canvases, punchy high-contrast typography, rounded geometry on a deliberate radius scale (e.g., consumer fintech, modern SaaS).

*Never default blindly to dark mode with purple/indigo glows, nor to cream surfaces with a trendy serif. Both are defaults; neither is a point of view.*

### Do Not Swap One Default for Another
Removing one tell by reaching for the next most likely choice just produces the next tell (purple gradient, then cream and serif, then whatever comes after). Before writing any UI code, write down four decisions, one line each, with the reason:

```text
Typeface: <display face / body face> because <why they fit this product>
Primary:  <one brand color, as a value> because <brand, reference or audience it comes from>
Radius:   <scale, e.g. 2px controls / 6px cards / full for avatars only> because <why>
Spacing:  <base unit and steps, e.g. 4px: 4 8 12 16 24 40 64> because <why>
```

- If the reason would be "it looks clean", "modern" or "premium", it is a default. Go back to the brand or ask.
- Set these in the theme (CSS variables, Tailwind config, shadcn tokens) before building components, so every component inherits them instead of the framework's starter values.
- Record them where the project keeps decisions (README, design notes, or the top of the theme file) so the next session does not decide again from scratch.

---

## 2. Iconography & Emoji Boundaries

### The UI Chrome Zero-Emoji Rule
- **No Unicode emojis in UI controls**: Never place emojis (🚀, ✨, 🔥, ⚡, 🎉, 💡, ❌, ✅, 👉) inside buttons, status badges, section headings, table headers, toasts, or navigation links.
  - *Bad*: `<button>🚀 Get Started</button>`, `<span class="badge">✨ New</span>`
  - *Good*: `<button>Get Started</button>`, `<span class="badge">New</span>` (with an optional vector icon)
- **User-Generated Content (UGC) Exemption**: Emojis are fully permissible inside actual user-submitted content (e.g., chat messages, customer review quotes, comment threads). The ban applies exclusively to application UI chrome.
- **Why**: Emojis render inconsistently across operating systems, cannot adapt to theme changes or `currentColor`, break typographic hierarchy, and immediately brand an interface as low-effort prototype copy.

### Unicode Symbols Count Too
- The zero-emoji rule also covers non-emoji Unicode symbols used as UI glyphs: arrows (`→`, `↗`, `➜`), check and cross marks (`✓`, `✔`, `✗`, `✕`), stars (`★`, `☆`), and decorative dingbats.
  - *Bad*: `<button>Get started →</button>`, `<li>✓ Unlimited projects</li>`, `★★★★★`
  - *Good*: `<button>Get started <ArrowRight className="size-4" aria-hidden="true" /></button>`, a `<Check />` icon in feature lists, a rating component with text for assistive technology (`aria-label="Rated 4.8 out of 5"`).
- **Why**: These glyphs take their size and baseline from whatever font renders them, so they drift between platforms and never line up with real icons, and screen readers announce them literally ("right arrow", "check mark").
- Ordinary typographic punctuation inside prose (an en dash in a range, `×` in dimensions) is not affected.

### Vector SVG Icon Standards
- Use dedicated, monochromatic vector SVG icon libraries (e.g., Lucide, Heroicons, Phosphor, Radix Icons).
- **Inherit Color**: Icons must inherit color via `currentColor` so they harmonize naturally with text and theme states.
- **Optical Sizing**: Match icon dimensions to adjacent text line-height:
  - `text-xs` / `text-sm` → `size-3.5` (14px) or `size-4` (16px)
  - `text-base` → `size-4` (16px) or `size-5` (20px)
  - `text-lg` / `text-xl` → `size-5` (20px) or `size-6` (24px)
  *(Note: `size-*` requires Tailwind v3.4+; use `w-4 h-4` for older versions).*
- **Accessibility**:
  - Decorative icons adjacent to text MUST include `aria-hidden="true"`.
  - Standalone icon buttons MUST include an explicit `aria-label` (e.g., `<button aria-label="Close dialog"><X className="size-4" aria-hidden="true" /></button>`).

---

## 3. Placeholder & Mock Asset Hygiene

### Local Asset Hallucination Ban
- **Never reference non-existent local file paths** (e.g., `<img src="/placeholder.svg" />`, `<img src="/images/hero.png" />`, `src="/avatar.jpg"`).
- If an asset is not yet available:
  - Use inline clean SVG illustrations or geometric background patterns.
  - Avoid unvetted external placeholder domains (`picsum.photos`, etc.) which fail under strict CSPs, offline sandboxes, or ad-blockers.
  - For user avatars, always implement an **Initials Fallback**:
    ```tsx
    <div className="flex size-8 items-center justify-center rounded-full bg-neutral-200 text-xs font-medium text-neutral-700 dark:bg-neutral-800 dark:text-neutral-300">
      EK
    </div>
    ```

### Input Placeholders are NOT Labels
- Never omit `<label>` in favor of placeholder text.
- Never duplicate the label inside the placeholder (e.g., `Label: "Email"`, `Placeholder: "Enter your email"` is redundant).
- Use placeholders strictly for syntax hints or authentic format examples:
  - Email: `alex@company.com`
  - Domain: `app.yourdomain.com`
  - Search: Use domain-specific prompts (`"Filter by account ID or name..."` instead of `"Search here..."`).

### Zero Tolerance for Lorem Ipsum
- Prohibit `Lorem ipsum...`, `"Sample description"`, `"Feature 1, Feature 2"`, and `"Title goes here"`.
- Always write authentic, domain-appropriate copy fitting the product's business context.

### Consistent, Plausible Data (Dashboards & Lists)
- In operational tools, data tables, and feeds, introduce organic variation:
  - **Statuses**: Blend multiple realistic states (`Active`, `Pending`, `Failed`, `Refunded`).
  - **Timestamps**: Use relative times (`4 mins ago`, `Yesterday, 18:22`, `Oct 14`).
  - **Numbers**: Make them plausible *and internally consistent*, not merely non-round. Totals equal the sum of their rows, percentages match their counts, and a chart's last point matches the KPI shown above it. Avoid suspiciously round values (`$100`, `99.9%`), but also avoid the opposite tic of attaching a delta such as `+12.5% from last month` to every KPI card. Show a comparison only where it informs a decision, and let some metrics be flat or down.

### No Fabricated Social Proof
- Do not invent proof: `"Trusted by 10,000+ teams"`, `"10x faster"`, `"99.9% uptime"`, star ratings, testimonials attributed to stock-sounding people (`"Sarah Chen, CTO at TechCorp"`), or logo clouds of companies that do not exist.
- Use real proof with its source when the product has it. Otherwise leave the section out, or mark it as an explicit placeholder (`[Customer quote needed]`) so it cannot ship unnoticed.

### The Dashboard Skeleton Is a Template Too
- An icon sidebar (Dashboard / Analytics / Settings), a row of four KPI cards, an area chart with a gradient fill and a "Recent activity" list is the dashboard equivalent of the three-card landing page.
- Start from the question the user opens this screen to answer and lead with that. The number of metrics and the chart types follow the data, not the template.

---

## 4. Visual Philosophy & Surface Hierarchy

### Color, Contrast & Surfaces
- **No Cliché Neon Gradients**: Avoid default dark mode surfaces dominated by saturated purple/violet/cyan glowing drop-shadows or borders (`box-shadow: 0 0 25px rgba(139, 92, 246, 0.5)`).
- **No Default Purple Primary**: Indigo, violet or purple as the primary, CTA or link color is the strongest "nobody chose this" signal, on light themes as much as dark ones. Watch for Tailwind `indigo-*`, `violet-*`, `purple-*`, values such as `#6366f1`, `#7c3aed`, `#8b5cf6`, `#a855f7`, and `--primary` hues around 255–280. If the brand really is purple, use its specific value and pair it with a non-default neutral ramp.
- **No Gradient Text, Few Gradients**: Never apply `bg-gradient-to-* bg-clip-text text-transparent` (or `-webkit-background-clip: text`) to headings or body copy. No purple-to-blue or purple-to-pink hero gradient and no gradient buttons by default. Prefer solid fills; allow at most one restrained gradient with close, analogous stops where it carries meaning.
- **No Background Filler Kit**: Blurred blobs or orbs parked behind the hero (absolutely positioned `blur-3xl` circles) and dot or grid patterns faded out with a radial mask are reflexive filler. Add background decoration only when it is part of the brand, not to make an empty hero feel busy.
- **Theme shadcn/ui Before Using It**: shadcn/ui and Tailwind are fine; shipping their starter look is the tell. Signs of an untouched theme: `components.json` still on `baseColor: "slate"` or `"zinc"`, `--radius: 0.5rem` and the generated `--primary`, and the stock card class string `rounded-lg border bg-card text-card-foreground shadow-sm` repeated across the page. Set the tokens from the Section 1 decisions first. Test: could someone tell your card from the documentation card in a screenshot?
- **Grounded Base Palette**: Use off-blacks tuned to the brand (for example a warm `#151311` or a cool `#0e1214`) rather than a framework value copied verbatim (`#0f172a` is Tailwind `slate-900`, `#0a0a0a` is `neutral-950`), balanced neutrals, and at most **one** intentional brand accent color.
- **Subtle Surface Steps**: Separate elevation through subtle contrast steps (`bg-neutral-900` over `bg-neutral-950`, or `bg-neutral-50` inside `bg-white`) rather than harsh borders around every element.
- **WCAG Contrast Compliance**: Ensure text meets WCAG 2.1 AA standards (minimum 4.5:1 contrast ratio for regular body text; 3:1 for large headings and UI boundary states). Never pair low-contrast muted gray text with faint dark surfaces.

### Layout & Composition
- **Break Card Uniformity**: Avoid the standard "3 equal cards in a row with an icon in a square". Explore:
  - Asymmetric hero layouts (one dominant focus block paired with concise supporting content).
  - Staggered masonry or Bento-style grids with varying cell weights.
  - Dense, informative list views with micro-metadata instead of oversized empty cards.
- **Viewport Stability**: Prefer `min-h-dvh` over `100vh` or `h-screen` to eliminate layout bouncing caused by mobile browser address bars. *(Note: requires Tailwind v3.4+ or custom CSS `min-height: 100dvh`).*

### Typography Discipline
- Avoid defaulting to generic sans-serif fonts without brand alignment. Pair typography deliberately with the product archetype.
- **There are two autopilot fonts now.** Inter, Geist, Roboto or a bare `system-ui` stack is the "never chose a font" default. Instrument Serif, Fraunces, Playfair Display, DM Serif Display or Cormorant as the display face is the "tried to look tasteful" default. Neither is banned; reaching for either because it came to mind first is the problem. Choose faces for a reason you can write down (Section 1) and pair a display face with a body face. A system font stack is still a legitimate choice for dense tools and native-feeling apps when it is the recorded decision rather than the fallback.
- **No Reflexive Headline Tricks**:
  - Do not italicize, color or gradient-fill one word of a headline as a habit (`Build <em>faster</em>`).
  - Do not put an uppercase `tracking-widest` eyebrow label above every heading. Use one where it adds information, such as a category.
  - Do not sprinkle monospace labels through a non-technical interface as decoration.
  - Do not end short headlines with a full stop (`"Ship faster."`). Headings are not sentences.
- Use `text-wrap: balance` on headlines and `text-wrap: pretty` on body copy to eliminate orphaned words.
- Use `tabular-nums` (`font-variant-numeric: tabular-nums`) on all numeric tables, metrics, and currency displays.

---

## 5. Semantic HTML, Accessibility & Interactive States

- **Zero Div-Buttons**: Never write `<div onClick={...}>`. Always use semantic `<button type="button">` or `<a href="...">`.
- **Semantic Page Landmarks**: Use `<nav>`, `<header>`, `<main>`, `<aside>`, `<section>`, `<article>`, `<figure>`, and `<footer>`.
- **Interactive Control States**: Every interactive control (`<button>`, `<a>`, `<input>`, `<select>`) must handle all interaction states:
  - Default / Idle
  - `:hover`
  - `:focus-visible` (visible ring indicator: `focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-primary`, never suppressed)
  - `:active` (tactile micro-feedback, e.g. `active:scale-95`)
  - `:disabled` (`disabled:opacity-50 disabled:pointer-events-none`)
- **Form Controls**:
  - Always link `<label htmlFor="id">` to its input.
  - Group related inputs using `<fieldset>` and `<legend>`.
  - Associate validation errors and hints via `aria-describedby`.

---

## 6. Async Lifecycle States (Loading / Empty / Error / Success)

For any component that fetches data, submits input, or manages asynchronous state, you must explicitly account for all four lifecycle states. *(Note: Static presentational components are exempt from artificial loading skeletons).*

1. **Loading State**:
   - Use shape-matching skeleton blocks (`animate-pulse` mimicking actual text lines and avatars).
   - Do NOT drop a solitary spinner in the center of an empty viewport.
2. **Empty State**:
   - Provide a helpful zero-data screen explaining what belongs here.
   - Include a primary call-to-action (e.g., "Create your first project").
3. **Error State**:
   - Provide clear inline recovery UI with an actionable retry button (e.g., "Failed to load invoices. [Try Again]").
   - Never fail silently or fall back to native `alert()`.
4. **Success State (Data-Rendered)**:
   - Clean, balanced presentation of the loaded data, free from layout shifts when transitioning from loading.

---

## 7. CSS & Tailwind Discipline

- **No Arbitrary Value Bloat**: Avoid random pixel classes (e.g., `w-[347px]`, `text-[#637281]`, `rounded-[13px]`). Anchor styles to design tokens (`w-80`, `text-muted-foreground`, `rounded-xl`). If custom sizing is strictly needed for alignment, define it via CSS variables or theme configuration.
- **Clean Z-Index Scale**: Never spray arbitrary values like `z-[9999]`. Use a standardized scale (`z-10`, `z-20`, `z-50`).
- **No Class Bloat**: Break 80+ character utility strings into small, focused subcomponents or compound styles.

---

## 8. Motion & Animation Restraint

- **Respect `prefers-reduced-motion`**:
  - Always provide a reduced-motion fallback: `motion-reduce:transition-none motion-reduce:animate-none`.
- **Hardware Acceleration**: Only animate CSS `transform` and `opacity`. Never animate layout-triggering properties (`width`, `height`, `top`, `margin`).
- **Snappy Micro-interactions**: Keep transition durations between 150ms and 250ms with `ease-out`. Avoid sluggish, floaty animations.
- **No Gratuitous Scroll Animations**: Do NOT wrap every card and heading in unprompted entrance animations.
  - The recognizable fingerprint is the same block on every section: Framer Motion `initial={{ opacity: 0, y: 20 }}` with `whileInView={{ opacity: 1, y: 0 }}`, or `data-aos="fade-up"` on everything. If every section enters the same way, the motion says nothing; remove it.
  - Use motion to mark a state change or to draw attention to one thing, as the exception rather than the wrapper around every element.

---

## 9. Copywriting Authenticity (Anti-Buzzword Policy)

- **Banned AI Marketing Clichés**: Never write:
  - *"Unlock the power of..."*
  - *"Elevate your experience"*
  - *"Seamless integration"*
  - *"Unleash your potential"*
  - *"Supercharge your workflow"*
  - *"Next-gen solution"*
  - *"Delve into..."*
  - *"Game-changer"*
  - *"Transform your [X]"*
  - *"Your [X], reimagined"*
  - *"Effortlessly [verb]"*
  - *"The all-in-one platform for..."*
- **Banned Rhythms**: The pattern gives copy away as quickly as the vocabulary does.
  - Contrast constructions: *"It's not just X, it's Y"*, *"Not X. Y."*
  - Three-beat fragment slogans: *"Fast. Simple. Secure."*
  - Title Case On Every Heading, Button And Label. Use sentence case unless the brand's style guide says otherwise.
- **Em Dashes Are Contested**: Some readers treat heavy em dash use as machine-written, but people use them too. A single em dash is not a tell; just do not make the dash the default joiner in every sentence.
- **Human Tone**: Write clear, active, concise copy that describes concrete capabilities:
  - *Bad*: "Supercharge your database performance with our next-gen engine."
  - *Good*: "Query across 10 million rows in under 12 milliseconds."

---

## 10. Editorial Restraint & Anti-Overengineering

When avoiding generic templates, models often over-compensate by making websites hyper-dense, overly technical, or structurally cluttered. Follow these rules:

1. **Zero Dynamic Layout Shift (CLS)**:
   - Dynamic text containers (e.g., tab content, active swatch descriptions) MUST reserve space using `min-h-*` tokens or CSS grid template rows so text variations never shift surrounding buttons or layout elements.
2. **Frameless Hierarchy (Banish Border & Container Soup)**:
   - Do NOT nest bordered cards inside bordered containers.
   - Let text, headlines, and actions sit **directly on the page surface**. Use whitespace and subtle tonal steps rather than enclosing every single item in a box.
3. **Audience-Centric Emotional Tone**:
   - Match the emotional frequency of the target demographic. Do not turn consumer apps or premium lifestyle brands into aerospace cockpits or cybersecurity consoles.
4. **Scope-Aware Metrics (No Marketing Metric Vomit)**:
   - *In Data Dashboards*: High data variance and technical metrics are encouraged (see Section 3).
   - *In Marketing / Landing Pages*: Do NOT dump unrequested technical specifications, decibel levels, or engineering jargon unless explicitly asked. Understated confidence is more effective than defensive metric vomiting.
5. **No Trivial Hover Zooms**:
   - Prohibit `hover:scale-105` or `group-hover:scale-110` on image cards. Use subtle opacity shifts or tranquil static presentation.
6. **No Generic Category Pill Tabs**:
   - Do not default to horizontal pill bars (`[All] [Item 1] [Item 2]`) over showcases like a generic blog. Present collections through curated editorial showcases, horizontal rails, or focused stages.
7. **Grid Uniformity Ban**:
   - Banning 3-column grids does NOT mean making 4 or 6 identical cards in a row. Use asymmetric arrangements, featured hero cards, or clean vertical flows.
8. **Card Simplicity & Typographic Restraint**:
   - Limit cards to at most **2 typographic roles** (e.g., headline + short supporting sentence).
   - Do not jam artificial numbers (`"01"`, `"Phase 1"`), timestamps, and 4 font styles into a single card.
9. **Visual-First Economy (No Encyclopedia Dumps)**:
   - Promotional pages are not user manuals. Limit sections to 1 primary headline (3-6 words) and 1-2 punchy sentences. Let imagery and whitespace do the work.
10. **Zero Chapter & Section Numbering**:
    - Never prefix sections with textbook labels like `"Section 01"`, `"Chapter 2"`, or `"03 / Architecture"`. Transitions should feel organic through typography and whitespace.

---

## 11. The Landing Page Skeleton

The sequence itself is the tell, before any color or font is chosen:

> centered hero → pill badge → oversized headline → two buttons (filled + ghost "Learn more") → logo cloud → three icon feature cards → "How it works" in three numbered steps → three pricing tiers with the middle one marked "Most popular" → FAQ accordion → full-width CTA band → four-column footer

- Do not assemble a page from this list. Order sections by what this product has to prove, and drop the ones it has nothing real for: no customers yet means no logo cloud, one plan means no tier table.
- Lead with the product itself. A real screenshot, a short recording or a live demo beats abstract icon cards. Prefer an asymmetric hero (copy on one side, product on the other) to a centered stack.
- Vary section structure; two consecutive sections should not share the same grid.

### Component-Level Tells

| Pattern | Instead |
| --- | --- |
| Pill badge above the hero headline (`"Introducing X"`, `"Now with AI"`) | Put real news in the copy or link a changelog; otherwise omit it. |
| Card with only a thick colored left border (`border-l-4 border-primary`) | Use spacing, a heading or a tonal surface; keep left rules for actual callouts and quotes. |
| One large radius on everything (`rounded-2xl`/`rounded-3xl` on every container, `rounded-full` on every button) | Apply the radius scale from Section 1 by element type; pill shapes for chips and toggles, not for every button. |
| Floating sticky pill navbar with glass effect (`backdrop-blur`, translucent background, `rounded-full`, shadow) | A plain header that fits the layout; glass only where content really scrolls underneath. |
| Fake terminal or browser window with red/yellow/green traffic-light dots around a snippet or screenshot | Show the real code block or screenshot; if it needs a frame, use a plain one. |
| Pulsing green dot with `"All systems operational"` or `"Live"` that no status source drives | Show status only when it is wired to a real status source. |

---

## 12. Ship-Readiness (Unfinished Work Reads as Generated)

Starter-template leftovers are among the first things people notice, and they are cheap to fix:
- **Document metadata**: The `<title>` is not still `"Vite + React"`, `"Create Next App"` or `"React App"`; the favicon is not the framework's logo; a meta description and an Open Graph/Twitter image exist.
- **No dead links**: No `href="#"`, no footer columns of pages that do not exist, no social icons pointing nowhere. Remove a link until its destination exists.
- **Every control works**: A theme toggle that does not switch, a button with no handler or a form with no submit handling and no feedback should be wired up or not rendered.
- **Mobile**: No horizontal scroll at 360px width. The menu button opens and closes the menu, keeps focus inside it while open, and closes it on navigation.
- **Overflow**: Long real strings (names, translations, large numbers) wrap or truncate on purpose; no text is clipped by, or runs behind, its container.
- **Spacing and alignment**: Values come from one spacing scale (Section 1), and edges that should align do. Near-misses of a few pixels read as machine-made.
- **Footer facts**: The copyright year is correct (or derived from the current date) and the company name is real.

---

## 13. Not Tells (Do Not Over-Correct)

Over-flagging produces its own look: grey, flat and timid. These are fine when chosen deliberately:
- **Bento grids**: People defend them; just vary the cell weights.
- **Dark mode itself**: Only the unrequested neon glow is the tell.
- **Restrained glassmorphism**: Fine where content really scrolls beneath it.
- **Mesh, gradient or blob backgrounds as a brand surface**: The evidence for these as tells is weak. Flag only the reflexive filler kit described in Section 4.
- **shadcn/ui, Tailwind, Lucide**: The tools are fine; untouched defaults are the tell.
- **Single elements**: One em dash, one accent color, rounded corners. The tell is the combination and the missing decision, not any one element.

Do not strip color, motion or personality to avoid tells. Replace defaults with decisions.

---

## Pre-Flight Verification Checklist

Before presenting frontend code or declaring a UI task complete, audit against this checklist:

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
