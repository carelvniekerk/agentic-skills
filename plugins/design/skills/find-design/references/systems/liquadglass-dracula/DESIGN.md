---
version: alpha
name: liquadglass-dracula
description: Calm, desktop-first dashboard design system from the Personal dashboard. A toned-down Dracula palette on solid surfaces, with Apple-style liquid glass on the control layer only (floating pill navigation, dialogs, tooltips, status chip), Inter for text and Fira Code for figures and times, tinted pills for meaning, and light and dark themes.

colors:
  canvas-dark: "#1e1f29"
  surface-dark: "#282a36"
  soft-dark: "#2c2e3b"
  soft-2-dark: "#343746"
  line-dark: "#3a3d50"
  ink-dark: "#f8f8f2"
  muted-dark: "#b7bad1"
  faint-dark: "#868db3"
  accent-dark: "#bd93f9"
  accent-tint-dark: "rgba(189,147,249,0.16)"
  success-dark: "#50fa7b"
  warning-dark: "#ffb86c"
  danger-dark: "#ff6e6e"
  info-dark: "#8be9fd"
  rose-dark: "#ff79c6"
  on-accent-dark: "#1e1f29"
  glass-dark: "rgba(40,42,54,0.62)"
  glass-line-dark: "rgba(248,248,242,0.10)"
  canvas-light: "#f4f3f8"
  surface-light: "#ffffff"
  soft-light: "#f7f6fb"
  soft-2-light: "#edebf5"
  line-light: "#e4e1ee"
  ink-light: "#22212c"
  muted-light: "#5c5972"
  faint-light: "#86839b"
  accent-light: "#6b50d2"
  accent-tint-light: "#eeeafc"
  success-light: "#14710a"
  warning-light: "#a34d14"
  danger-light: "#cb3a2a"
  info-light: "#036a96"
  rose-light: "#a3144d"
  on-accent-light: "#ffffff"
  glass-light: "rgba(255,255,255,0.66)"
  glass-line-light: "rgba(34,33,44,0.09)"
  chart-1: "#338ced"
  chart-2: "#e76624"
  chart-3: "#00a888"
  chart-4: "#d28e05"
  chart-5: "#e24d8b"
  chart-6: "#0aac23"
  chart-7: "#9887ef"
  chart-8: "#eb6263"
  scrim: "rgba(12,12,20,0.42)"

typography:
  display:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 40px
    fontWeight: 650
    lineHeight: 1.05
    letterSpacing: -0.025em
  hero-title:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 30px
    fontWeight: 650
    lineHeight: 1.15
    letterSpacing: -0.015em
  figure:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 23px
    fontWeight: 650
    lineHeight: 1.15
    letterSpacing: -0.01em
  card-title:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 15px
    fontWeight: 650
    lineHeight: 1.3
    letterSpacing: -0.005em
  body:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0
  body-small:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0
  label-caps:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: 0.07em
  pill:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: 0
  button:
    fontFamily: "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: 13px
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: 0
  mono:
    fontFamily: "Fira Code, ui-monospace, Menlo, Consolas, monospace"
    fontSize: 12.5px
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: 0

rounded:
  tick: 9px
  chip: 8px
  input: 12px
  row: 14px
  tile: 18px
  card: 20px
  hero: 24px
  dialog: 22px
  pill: 999px
  full: 999px

spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 20px
  xl: 28px
  page: 16px
  content-max: 1280px

components:
  button-primary:
    backgroundColor: "{colors.accent-dark}"
    textColor: "{colors.on-accent-dark}"
    typography: "{typography.button}"
    rounded: "{rounded.pill}"
    padding: 8px 14px
  button-ghost:
    backgroundColor: "{colors.accent-tint-dark}"
    textColor: "{colors.accent-dark}"
    rounded: "{rounded.pill}"
    padding: 8px 14px
  card:
    backgroundColor: "{colors.surface-dark}"
    rounded: "{rounded.card}"
    padding: 20px 22px
  stat-tile:
    backgroundColor: "{colors.surface-dark}"
    rounded: "{rounded.tile}"
    padding: 14px 16px
  event-row:
    backgroundColor: "{colors.soft-dark}"
    rounded: "{rounded.row}"
    padding: 11px 14px 11px 18px
  nav-pill:
    backgroundColor: "{colors.glass-dark}"
    rounded: "{rounded.pill}"
    padding: 5px
  nav-item-active:
    backgroundColor: "{colors.accent-dark}"
    textColor: "{colors.on-accent-dark}"
    rounded: "{rounded.pill}"
    padding: 8px 16px
  dialog:
    backgroundColor: "{colors.surface-dark}"
    rounded: "{rounded.dialog}"
  pill-status:
    backgroundColor: "{colors.soft-2-dark}"
    textColor: "{colors.muted-dark}"
    typography: "{typography.pill}"
    rounded: "{rounded.pill}"
    padding: 2px 9px
  input:
    backgroundColor: "{colors.soft-dark}"
    textColor: "{colors.ink-dark}"
    rounded: "{rounded.input}"
    padding: 8px 12px
  tab-segment:
    backgroundColor: "{colors.soft-2-dark}"
    rounded: "{rounded.row}"
    padding: 4px
  tooltip:
    backgroundColor: "{colors.ink-dark}"
    textColor: "{colors.canvas-dark}"
    rounded: "{rounded.input}"
    padding: 8px 11px
---

# Liquadglass Dracula dashboard design system

## Overview

This is the look of a personal dashboard that gathers the day: agenda, a kanban board of tasks, communications, news, weather, and a finance view.
It is meant to be read at a glance on a laptop and still work on a phone.
The file name follows the author's own label, "liquadglass-dracula": the Dracula palette, softened, with liquid glass on the layers that float.

An earlier version used a saturated indigo hero and uniformly coloured blocks and read as generic.
The current rules came from that critique.

1. **Dracula, toned down.** The classic colours (purple #bd93f9, green #50fa7b, orange #ffb86c, cyan #8be9fd, pink #ff79c6) are used for meaning and for one accent, in tinted pills and small dots, not as large fills.
2. **Glass is the control layer only.** The navigation pill, dialogs, tooltips, the status chip and the weather chip are blurred. Content stays on solid surfaces so that text keeps its contrast.
3. **Visual elements carry interactions.** Donut slices and legend rows highlight each other, chart columns show a guide line and a tooltip on hover, stat blocks that link somewhere lift on hover, kanban cards drag, and every card collapses.
4. **Light and dark both exist.** The theme follows the system and can be forced with `data-theme` on the root element. Light is the default; the Dracula palette is the dark theme.

## Colors

### Surfaces and text

| Role | Dark | Light |
| --- | --- | --- |
| Page (`--bg`) | #1e1f29 | #f4f3f8 |
| Card (`--surface`) | #282a36 | #ffffff |
| Row and inset (`--soft`) | #2c2e3b | #f7f6fb |
| Track and chip (`--soft2`) | #343746 | #edebf5 |
| Divider (`--line`) | #3a3d50 | #e4e1ee |
| Text (`--ink`) | #f8f8f2 | #22212c |
| Secondary (`--muted`) | #b7bad1 | #5c5972 |
| Tertiary (`--faint`) | #868db3 | #86839b |

The page is not flat. Two soft colour-mix washes sit behind it, fixed to the viewport: the accent at 10% from the top left and the rose at 7% from the top right.

### Accent and meaning

- **Accent** (`--indigo`): #bd93f9 in dark, #6b50d2 in light. It is the single accent: active tab, primary button, today's date, focus ring, links in summaries.
- Text on the accent uses `--on-accent`: #1e1f29 in dark, white in light.
- **Success** #50fa7b / #14710a for done, live and gains. **Warning** #ffb86c / #a34d14 for doing, heads-up and amber alerts. **Danger** #ff6e6e / #cb3a2a for critical and losses. **Info** and **teal** #8be9fd / #036a96. **Rose** #ff79c6 / #a3144d for countdowns.
- Each meaning has a tint for fills: the colour at 12 to 16% in dark, a pale tint in light. A pill is the tint plus the full colour as text.
- Source labels use the same system: mail red, calendar blue, chat violet.

### Charts

Series colours are `--s1` to `--s8` and are set per theme: blue #338ced, orange #e76624, green #00a888, amber #d28e05, pink #e24d8b, green #0aac23, violet #9887ef, red #eb6263 in dark, with brighter variants in light.
Gains use a green donut and losses a red one.
Use donuts only where parts of a whole read well, and bars or lines otherwise.
Partial or estimated data is drawn at 55% opacity.

## Typography

- **Inter** (400 to 700) for all text, **Fira Code** (400, 500) for times, durations, figures in lists and tables, and tags. Both load from Google Fonts, with system fonts as fallback.
- Display figure 40px / 650, hero title 30px (24px on a phone), stat figure 23px, card title 15px / 650 in sentence case, body 15px / 1.5.
- Small caps-style labels are 11px, 600, +0.07em, uppercase, in `--muted`.
- Numbers in tables and rows use the mono face and right alignment. Amounts can be blurred with a privacy toggle (`filter: blur(7px)`).
- Hero and card headings use negative tracking (-0.015em to -0.025em) and `text-wrap: balance`.

## Layout

- Page container is 1280px wide, centred, with 16px side padding and 56px at the bottom.
- The overview is a two-column grid at 1.35fr and 1fr with a 16px gap, collapsing to one column at 900px. The finance panes use two equal columns.
- Stat blocks are an auto-fit grid, 170px minimum, 12px gap. In the finance hero the grid is three across, two on a phone.
- The agenda is a day column (66px date tile) beside a list of event rows, stacking below 560px.
- Navigation: a sticky floating glass pill at the top (top: 8px) holding the view links and the actions, with the finance view's own segmented tabs below it.
- Every card has a collapse chevron in its heading row. A collapsed card shows only the heading.

## Elevation & Depth

- **Cards** carry a 1px `--line` border and a soft shadow: light `0 1px 1px` plus `0 10px 26px -16px` in ink at 22%; dark an inset 3% white top edge plus `0 14px 32px -20px` black at 75%.
- **Glass** (`--glass`: dark rgba 40,42,54 at 62%, light white at 66%, with a 1px `--glass-line` border) is used for the nav pill (blur 20px, saturate 1.6), the "now" chip in the hero (blur 16px, saturate 1.4), the dialogs (surface at 88%, blur 26px, saturate 1.5) and the tooltip (blur 14px).
- **Dialog scrim** is `rgba(12,12,20,.42)` with a 3px blur.
- **Hero**: a quiet surface with three radial colour hints (accent 20% from the left, rose 13% from the right, teal 12% from the bottom) and no saturated gradient.
- Blocks and cards never use glass, because blurred text loses contrast.

## Shapes

- Pills (999px) for buttons, navigation, status and filter chips.
- 24px hero, 22px dialogs, 20px cards, 18px stat blocks, 16px for event rows, kanban columns and day tiles, 14px for kanban cards and the segmented control, 12px for inputs and callouts, 8 to 9px for ticks and tags.
- A 3px bar on the left edge of an event row carries its category colour (accent for work, green personal, amber blocked, faint for holidays and empty). Stat blocks carry a 3px top border in their colour, and the finance hero blocks a 3px left border.
- Section headings in cards start with an 8px dot in the card's accent.

## Components

### Navigation and controls

- Nav item: 8px 16px, 600, muted. Hover fills `--soft2`. Active fills the accent with `--on-accent` text.
- Buttons are pills at 13px / 600. Primary is accent fill. Ghost is accent tint with accent text. Hover brightens by 7%, press scales to .97.
- Inputs have a 12px radius and a 1px `--line`. Focus removes the outline, sets the border to the accent and adds a 3px accent-tint ring.
- Ticks are 28px rounded squares with a 2px border, filled success green with a white check when done.
- Segmented tabs (finance): a `--soft2` track with 4px padding, the selected tab is `--surface` with the card shadow.
- Scope filters are small pills; the pressed one uses accent tint, accent border and accent text.

### Cards, tiles and rows

- **Card**: `--surface`, 20px radius, border and shadow as above, 20px 22px padding, heading with a dot, a count pill and a collapse chevron.
- **Stat block**: label in caps, value 23px, a muted sub line truncated with an ellipsis, a 3px top border in its colour. Linked blocks lift 2px on hover and mix their colour into the border.
- **Event row**: `--soft`, 14 to 16px radius, grid of time (mono), title and meta, and an action. Today's date tile is filled accent. The live event has a success border and ring, the next one an accent ring, past events 50% opacity, deleted ones struck through.
- **Kanban**: four columns (Backlog, Today, Doing, Done) with a coloured dot in the column header (faint, accent, amber, green). Cards lift 1px on hover. A drop target shows a 3px accent line above, and a dropped card flashes an accent ring for 1.6s. A thin progress bar in the board header fills green.
- **Pills**: neutral, ok, warn, crit, info. 11px, 600, 2px 9px.
- **Callouts**: heads-up and alerts are an amber tint with amber bold lead text, 12px radius.
- **Flags**: soft row with a 3px amber left border.

### Charts and data

- Charts are SVG, full width, with 11px mono axis text in `--muted`, 1px `--line` gridlines, 2px rounded lines, dots with a surface-coloured ring.
- Hover on a chart column shows a dashed guide line and a point, and a tooltip. The tooltip is ink on page colour, 12px, with a soft shadow.
- Donuts are 190px with the total in the centre (label 11px, figure 19px / 650, sub line mono). Hover on a slice or a legend row dims the others to 28%.
- Horizontal bars are 8px high with a `--soft2` track, 4px radius.
- Diverging bars have a centre axis at 50% and colour left and right differently.
- Tables are 12.5px, mono for numbers, uppercase 11px headers in `--faint`, 1px row dividers, horizontally scrollable on a phone.

## Motion

- Views fade and rise 6px over 260ms with `cubic-bezier(.2,.8,.2,1)`. Dialogs scale from .97 over 200ms.
- Hover and colour transitions are 120 to 200ms. Collapse chevrons rotate. The board progress bar animates width over 350ms.
- `prefers-reduced-motion: reduce` disables all animation and transitions.

## Do's and Don'ts

### Do

- Use one accent, and let the Dracula colours show up in small tinted pills, dots and chart series.
- Keep text on solid surfaces and put glass on layers that float over content.
- Pair every colour with text or an icon, because pills and dots alone do not carry meaning for colour-blind readers.
- Set figures in the mono face and align them to the right.
- Keep the light theme readable: the semantic colours darken in light mode.
- Make hover reveal detail (tooltips, highlights) and not only decoration.

### Don't

- Don't use saturated gradient fills for hero areas or buttons.
- Don't use glass on cards, lists or tables.
- Don't colour every stat block differently without a meaning behind it.
- Don't put more than one accent-filled control in a row of actions.
- Don't use pure black, and don't use the neon Dracula colours as large backgrounds.
- Don't show personal amounts without the blur toggle available.

## Responsive Behavior

- Breakpoints: 900px (two columns become one, hero title 30px to 24px, finance hero stacks), 760px (two-column lists stack), 560px (agenda day header becomes a row, nav pill radius 22px and smaller nav padding, finance blocks two across), 480px and 420px (dialog grids collapse, weather bars hidden).
- The nav pill wraps rather than scrolls. The finance tab strip scrolls horizontally.
- Tap targets are at least 28px for ticks and 36px for pills, with whole rows clickable.

## Iteration Guide

1. Set the surface tokens for both themes first, then the accent and the five meanings with their tints.
2. Build the card, stat block and event row on solid surfaces.
3. Add the glass control layer last: nav pill, dialogs, tooltip, status chip.
4. Check each page in light and dark, and check contrast of every pill against its tint.
5. Check that a single accent-filled control is visible per area.

## Known Gaps

- Written on 2026-12-18 from the dashboard's CSS (the base theme, the redesign block and the Dracula glass block). The markup and scripts were not read in full, and figures, accounts and messages shown in the dashboard are deliberately not part of this file.
- The earlier base theme (indigo gradient hero, light-only) is overridden by the Dracula glass block and is not described here.
- Fonts load from Google Fonts, so the first paint depends on the network.
- The wording "liquid glass" describes the look the author asked for and does not claim to reproduce any vendor's specification.
