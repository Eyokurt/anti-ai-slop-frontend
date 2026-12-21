# Toolchain: enforcing the contract

Pick by the project's stack. Check each tool's current docs for version support before
recommending it; propose installs in the report and install only with the user's go-ahead.

## Design-system lint (code-level drift)

- **`@shadcn/lint`**, for Tailwind v4 projects (React, Vue, Svelte; shadcn/ui itself not
  required), on ESLint or Oxlint. Built for agents: each error says what to use instead, drawn
  from the project's components, variants and theme. Rules: `no-restyle` (className overrides on
  components, with per-component `contracts`), `no-raw-colors`, `no-arbitrary-values`,
  `no-inline-styles`, `no-unknown-classes`, `require-static-classes`. Setup:
  https://github.com/shadcn-ui/lint (its `SETUP.md` is written for agents). Map the contract's
  "allowed overrides" per component to `no-restyle` contracts.
- **Tailwind v3**: `eslint-plugin-tailwindcss` (`no-arbitrary-value`, `no-custom-classname`)
  covers part of the same ground.
- **Plain CSS / SCSS**: `stylelint` with `stylelint-declaration-strict-value` to require
  variables for `color`, `background-color`, `font-size`, `z-index`, `border-radius`.

## Accessibility

- Code: `eslint-plugin-jsx-a11y` (React), `eslint-plugin-vuejs-accessibility` (Vue), the Svelte
  compiler's built-in a11y warnings.
- Rendered: `axe-core`, or `@axe-core/playwright` inside e2e tests.

## Rendered and regression

- Playwright `expect(page).toHaveScreenshot()` at the contract's breakpoints, for screens that
  must not drift.
- Lighthouse CI for title, meta description, contrast and performance basics.
- Storybook (plus a visual-review service if the team has one) when the project already uses it.

## AI-tell scan

- `scripts/slop_scan.py` in this skill: no dependencies, `--fail-on warn` for a gate, `--json`
  for tooling. Copy it into the project (for example `scripts/slop_scan.py`) when it should run
  in CI.
- `npx impeccable detect src/` is a separate open-source detector with overlapping rules; useful
  as a second opinion.

## Making agents use it

1. One script that runs the whole set, e.g. in `package.json`:
   `"lint:ui": "eslint . && python3 scripts/slop_scan.py src --fail-on warn"`.
2. One line in `AGENTS.md` / `CLAUDE.md`:
   `After changing UI, run npm run lint:ui and fix every error before reporting done.`
3. The same script in CI on pull requests that touch UI files.
