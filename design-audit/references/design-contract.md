# The design contract

A contract is the written set of design decisions an audit checks against. Without one, an audit
can only compare the UI with generic taste; with one, every finding points at a decision.

It lives in three places that must agree:

1. **`DESIGN.md`** at the repo root: the decisions and their reasons, in prose an agent reads
   before building UI. Google's Stitch popularised this file name and format; any agent that
   writes UI can read it.
2. **Theme tokens**: the decisions as code (CSS variables / Tailwind `@theme`, a tokens file).
   `DESIGN.md` names roles; tokens carry values.
3. **Enforcement**: lint rules that fail when code leaves the tokens (see `toolchain.md`), and
   `.slopscan.json` `intent` entries for tells the project accepts on purpose.

## Drafting one from existing code

When a project has none, derive the draft from what the code already does, never from taste:

- Colours: collect CSS variables and the most used colour utilities (the scanner's
  `arbitrary-values` and `ai-purple` output helps). The most used non-neutral is the de facto
  primary.
- Type: font imports and `font-family` declarations.
- Radius and spacing: the most used `rounded-*`, `p-*`, `gap-*` values. Repeated arbitrary values
  (`text-[11px]` used 200 times) are tokens nobody named yet: name them.
- Components: the component folder (`components/ui`), its variants and sizes.

Write each value with where it came from, and mark every choice the code does not settle as
`TODO(decide)`. Ask the user to settle the TODOs; then the draft becomes the contract.

## Template

```md
# Design

## Identity
Who uses this and in what setting. One or two real reference products or materials, and what to
take from each. What this product must not look like.

## Colour
| Role | Token | Value | Use |
|------|-------|-------|-----|
| primary | --primary | ... | main actions, links |
| surface / surface-raised | ... | ... | page, cards |
| foreground / muted | ... | ... | body text, secondary text |
| danger / success / warning | ... | ... | states only |
Contrast: body text >= 4.5:1 on every surface it sits on.

## Type
Display face, body face, mono face, and why. Size scale (token names), weights in use, where
tabular numbers apply.

## Space and shape
Spacing scale (e.g. 4 / 8 / 12 / 16 / 24 / 32 / 48). Radius by role (controls, cards, overlays,
avatars). Border and shadow usage, one line each.

## Components
Library and folder. Per component: variants and sizes that exist, and which className overrides
pages may apply (layout only, spacing, typography...). These become `@shadcn/lint` contracts.

## Motion
What animates and why (state change, attention). Durations and easing. Reduced-motion behaviour.

## Copy
Voice in one line. Words this product uses for its core objects. Number and date formats.

## Decisions log
Dated entries for choices that look like tells but are deliberate, with the reason. Each one
also goes into `.slopscan.json` under `intent` so the scanner reports it as accepted.
```
