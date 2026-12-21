---
name: design-audit
description: Audit UI after it is built or changed - check it against the project's design contract (DESIGN.md, tokens, lint rules), run a deterministic AI-tell scan, render it at real viewports, and report evidence-backed findings. Use after frontend work, before a UI pull request, or when asked to review a design, check it against the design system, or judge whether it looks AI-generated.
---

# Design audit

`anti-ai-slop-frontend` says how to build UI; this skill checks what was built. An audit is
evidence work: every finding carries a `file:line`, a command's output or a screenshot. Report
first. Fix only when the user asks, then audit again.

Four words carry this skill:
- **contract**: the project's written design decisions: `DESIGN.md`, theme tokens, the lint
  rules that enforce them, and recorded exceptions.
- **drift**: code that departs from the contract (a raw colour, an arbitrary size, a restyled
  component).
- **tell**: a pattern that reads as "nobody chose this" (the scanner's rules, plus the catalogue
  in `anti-ai-slop-frontend`).
- **evidence**: what makes a lead a finding. A scanner hit is a lead until you have looked at it
  in context.

## 1. Scope

Take what the user named (paths, a URL, a PR). Otherwise take the UI files changed against the
base branch (`git diff --name-only <base>...HEAD`, filtered to markup and style files) and the
screens that render them.

Done when you have a list of files and a list of screens (route + state) to render.

## 2. Read the contract

Look for, in this order: `DESIGN.md` (root or `docs/`), theme tokens (`@theme` / `:root`
variables in the global CSS, `tailwind.config.*`, a tokens JSON), `components.json`, lint
configs with design rules (`@shadcn/lint`, stylelint), Storybook, `.slopscan.json`.

- A contract's decisions outrank generic tells: a purple primary recorded as the brand is not a
  finding.
- No contract is itself the first finding (P1). Draft one from what the code already does,
  following [references/design-contract.md](references/design-contract.md), mark every guess
  `TODO(decide)`, and put the open decisions to the user. The brand comes from the user or the
  code, never from you.

Done when you can name the primary colour, the type faces, the radius scale, the spacing scale
and the component library, each from the contract or listed as "no decision recorded".

## 3. Deterministic checks

1. Run the project's own checks that exist in `package.json` (or the stack's equivalent): lint,
   typecheck, UI tests.
2. Run the scanner on the scope:
   `python3 -I <this skill's dir>/scripts/slop_scan.py <paths> --json`
   It groups findings by rule with one fix hint each, aggregates project-level patterns (theme
   left at shadcn defaults, default fonts, the cream + serif cluster, repeated arbitrary values)
   and honours `slop-ignore` comments and `.slopscan.json` (`exclude`, `disable`, and `intent`
   for decisions the contract accepts). `--fail-on warn` makes it a gate.
3. When the project lacks design lint or a11y lint, note which tools fit its stack from
   [references/toolchain.md](references/toolchain.md) for the report. Installing them is the
   user's call.

Done when every tool has run, or has a one-line reason it could not.

## 4. Rendered checks

The scanner reads code; people judge pixels. Start the app the way the project documents it
(the `run` skill or the browser pane can drive it). For each screen in scope:

- Screenshot at 375, 768 and 1280 px wide, in light and dark if both exist. Save them where the
  report can link them.
- In the page, check: horizontal overflow (`document.documentElement.scrollWidth >
  innerWidth`), clipped text (elements whose `scrollWidth > clientWidth` without a scroll
  container), `document.title`, the favicon link, `a[href="#"]`. Run axe-core when the project
  has it (`node_modules/axe-core/axe.min.js`).
- Tab through the first 15 focusable elements and confirm each shows a visible focus.
- Force loading, empty and error states on data views where it is cheap (an empty fixture,
  offline). List the ones you could not reach.
- With animation present, emulate `prefers-reduced-motion: reduce` and look again.

If the app cannot run, audit the code only and mark the rendered checks "not run" with the
reason.

Done when every screen has its three widths captured or a stated reason.

## 5. Judgement pass

With the screenshots open, look for what no scanner sees:

- **Swap test**: change the logo and the words; could this screen belong to an unrelated
  product? Then it has no identity, whatever its colours.
- **Focal point**: each screen has one thing the eye lands on first.
- **Rhythm**: spacing follows the scale, edges align, radius follows component role.
- **Copy**: specific to this product, with real numbers and names.
- The tell catalogue in `anti-ai-slop-frontend`, when that skill is available.

Then verify every scanner lead in context: confirm it, or mark it a false positive with the
reason (a check mark inside a mock terminal is content, not an icon). Only confirmed leads become
findings.

## 6. Report

Lead with the verdict in two sentences: does the UI express a coherent, product-specific system,
and what is the single most important fix. Then:

| Sev | Area | Where | Evidence | Fix direction |
|-----|------|-------|----------|---------------|

- **Sev**: P0 blocks use or ship (broken flow, scaffold title, missing alt on key images), P1
  breaks the contract or WCAG AA, P2 a visible tell or inconsistency, P3 polish.
- **Area**: contract & drift, tells, accessibility, responsive & ship-readiness, states.
- **Where**: `file:line`, or `screen @ width` with the screenshot path.
- **Fix direction**: name the contract token, component or variant to use. If the contract has
  no answer, say which decision is missing.

Close with **Not checked** (everything skipped and why) and **Make it stick**: the lint rules,
`package.json` script, `AGENTS.md` line and `.slopscan.json` intent entries that would catch these
findings next time (see [references/toolchain.md](references/toolchain.md)).

Done when every confirmed finding is in the table and every unrun check is under Not checked.

## 7. Fixing, when asked

Fix in severity order, using contract tokens and components. Then rerun steps 3 and 4 on the
touched screens and show the before and after counts. A fix that trades one default for another
(purple gradient for cream and serif) is a new finding, not a fix.
