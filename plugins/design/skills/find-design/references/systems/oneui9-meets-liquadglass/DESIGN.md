---
version: alpha
name: oneui9-meets-liquadglass
description: Dark, phone-first health-app design system from the Crux climbing log. One UI shapes (large borderless rounded cards, pill buttons, roomy rows) on a near-black page washed with a different pair of hues per section, with iOS-style liquid glass reserved for the floating layers (top bar, tab bar, sheet header, toast). No brand accent colour, chalk-white primary, and colour kept for what is coloured at the gym.

colors:
  canvas: "#090d10"
  canvas-deep: "#0b0e11"
  panel: "rgba(17,21,26,0.72)"
  panel-solid: "#151a1f"
  panel-raised: "#20262d"
  sheet: "#14181c"
  hairline: "rgba(255,255,255,0.09)"
  ink: "#f4f4f2"
  muted: "#a3a8ae"
  on-ink: "#111214"
  focus: "#1fb6ff"
  success: "#62c98d"
  warning: "#e3a24a"
  danger: "#e5645f"
  info-cyan: "#6fb6d6"
  info-pink: "#d98bb4"
  info-purple: "#a493e6"
  info-yellow: "#e2cf6a"
  glass-fill: "rgba(24,26,30,0.9)"
  glass-bar: "rgba(9,12,15,0.5)"
  glass-sheet-head: "rgba(22,27,32,0.6)"
  glass-toast: "rgba(34,36,40,0.58)"
  glass-edge: "rgba(255,255,255,0.2)"
  scrim: "rgba(8,9,10,0.7)"
  hold-jug: "#63c08a"
  hold-pinch: "#57b6c4"
  hold-sloper: "#6f93e6"
  hold-edge: "#a886e8"
  hold-crimp: "#ea8f58"
  hold-pocket: "#dd5a58"
  ring-hold: "#ff79c6"
  ring-start: "#50fa7b"
  ring-top: "#8be9fd"
  ring-foot: "#ffb86c"

typography:
  display-hero:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 52px
    fontWeight: 700
    lineHeight: 1
    letterSpacing: -0.02em
    fontStretch: 88%
  figure:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: -0.01em
    fontStretch: 88%
  h1:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 30px
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: -0.015em
  h2:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 21px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: -0.015em
  h3:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 1.45
    letterSpacing: 0
  brand:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 22px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: -0.01em
  body:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: 0
  body-small:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 13.5px
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: 0
  caption:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: 0
  button:
    fontFamily: "Archivo, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 1
    letterSpacing: 0

rounded:
  chip: 999px
  thumb: 16px
  input: 16px
  photo: 20px
  card-route: 24px
  card: 26px
  sheet: 30px
  pill: 999px
  full: 999px

spacing:
  xxs: 4px
  xs: 6px
  sm: 10px
  md: 12px
  lg: 16px
  xl: 20px
  xxl: 28px
  page: 16px
  tab-bar-clearance: 112px
  top-bar-clearance: 66px

components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.on-ink}"
    typography: "{typography.button}"
    rounded: "{rounded.pill}"
    height: 50px
    padding: 13px 20px
  button-secondary:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.pill}"
    height: 38px
    padding: 8px 16px
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    height: 50px
  button-success:
    backgroundColor: "{colors.success}"
    textColor: "#0e1a13"
    rounded: "{rounded.pill}"
  button-danger:
    backgroundColor: "{colors.danger}"
    textColor: "#1d0d0c"
    rounded: "{rounded.pill}"
  fab:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.on-ink}"
    rounded: "{rounded.full}"
    size: 56px
  card:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.card}"
    padding: 18px 20px
  card-route:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.card-route}"
    padding: 12px 14px 12px 12px
  tiles:
    backgroundColor: "{colors.panel-solid}"
    rounded: "{rounded.card}"
    padding: 14px 12px 13px 20px
  tab-bar:
    backgroundColor: "{colors.glass-fill}"
    rounded: "{rounded.full}"
    padding: 5px
  tab-pill:
    backgroundColor: "rgba(255,255,255,0.13)"
    rounded: "{rounded.full}"
  sheet:
    backgroundColor: "{colors.sheet}"
    rounded: "{rounded.sheet}"
  chip:
    backgroundColor: "rgba(255,255,255,0.07)"
    textColor: "#c3c5c8"
    rounded: "{rounded.chip}"
    padding: 3px 9px
  chip-filter:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.ink}"
    rounded: "{rounded.chip}"
    height: 40px
  input:
    backgroundColor: "{colors.canvas-deep}"
    textColor: "{colors.ink}"
    rounded: "{rounded.input}"
    height: 48px
    padding: 12px 14px
  toast:
    backgroundColor: "{colors.glass-toast}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: 11px 18px
---

# Crux design system

## Overview

Crux is a personal climbing log for indoor bouldering and rope routes.
It should feel like a first-party health app: One UI shapes with a touch of liquid glass, calm, roomy and dark.
The file name follows the author's own label, "oneui9-meets-liquadglass", and describes this mix: One UI geometry for everything that holds content, glass for everything that floats above it.

Three decisions define the look.

1. **No accent colour of the app's own.** Type and the primary button are chalk white (`ink`). Colour appears only where the gym has colour: the holds of a route, and the grade tier drawn as a hold. Green, amber and red mean sent, check and danger, and nothing else.
2. **Content sits on borderless, very round cards.** Cards have no outline and a 24 to 26px radius. A 3px stripe on the left edge is the only alert treatment.
3. **Glass is the floating layer only.** The top bar, tab bar, sheet header and toast are blurred and lit along their top edge, and the content scrolls underneath them. Cards themselves are never glass.

An earlier version read as cheap and generic.
The fixes that mattered were to drop a brand accent, to remove outlines and shadows from cards, and to give every section its own colour wash behind the content.

## Colors

### Surfaces

- `canvas` (#090d10) is the page, and `canvas-deep` (#0b0e11) is the inset of inputs, bars and thumbnails.
- `panel` (rgba 17,21,26 at 72%) is the card. It is translucent so the page wash shows faintly through it.
- `panel-solid` (#151a1f) is used where translucency would hurt, such as the divided tile block.
- `panel-raised` (#20262d) is the step above a card. Use it for secondary buttons and chips, and for cards that sit inside a sheet.
- `sheet` (#14181c) is the bottom sheet body.
- `hairline` is white at 9%. It is used for dividers and the glass edge, never as a card outline.

### Text

- `ink` (#f4f4f2) is all primary text and the primary button fill. `on-ink` (#111214) is text on that fill.
- `muted` (#a3a8ae) is labels, captions and secondary lines. Placeholder text is #6f7277.

### Meaning

- `success` #62c98d for a send, `warning` #e3a24a for a check or an alert stripe, `danger` #e5645f for destructive actions and the recording mic.
- `focus` #1fb6ff is the focus ring, the today marker and the weekly bars. It is the only blue in the interface and it is not an accent.
- `info-cyan`, `info-pink`, `info-purple` and `info-yellow` exist for chips and charts. Use them sparingly.
- Chips use a tinted fill of their colour at 14% with the full colour as text.

### Hold colours

Each grade tier is a hold with its own colour, running from cool to hot like a gym circuit.
Jug #63c08a, pinch #57b6c4, sloper #6f93e6, edge #a886e8, crimp #ea8f58, pocket #dd5a58.
The tier bands are the author's judgement and not a standard.
A solid outline on a hold badge means the gym's own grade, and a dashed outline means an estimate.

### Photo overlay rings

Rings on route photos use fixed, vivid colours because they sit on photographs and not on the theme: hold #ff79c6, start #50fa7b, top #8be9fd, foot #ffb86c.
Uncertain holds use a dashed ring.
Every ring carries a 2px dark halo so it reads on any photo.

### Section washes

The page behind the content is a wash that flows in from the top and fades into a deep blue-green.
Each section has its own hue triplet (r,g,b), set on `body[data-page]`.
The wash is `radial-gradient(125% 58% at 12% -4%, g1 at .78)`, `radial-gradient(105% 60% at 104% 8%, g2 at .52)` and a vertical `linear-gradient` from g2 at .2 through g3 at .24 to g3 at .14, fixed to the viewport.

| Page | g1 | g2 | g3 |
| --- | --- | --- | --- |
| Home | 214,146,36 | 74,150,92 | 36,96,128 |
| Routes | 150,96,220 | 214,96,150 | 60,84,170 |
| Sessions | 70,170,110 | 40,150,160 | 120,150,50 |
| Health | 222,84,104 | 226,140,60 | 130,70,150 |
| More | 60,130,220 | 100,96,210 | 40,130,140 |

## Typography

One family throughout: Archivo, variable on weight (400 to 800) and width (62 to 125), loaded from Google Fonts.
System fonts are the fallback.
Body text runs at normal width.
Figures run at 88% width with tabular numerals so that long values and durations fit and columns align.

- Hero figure 52px / 1, tile figure 32px / 1.05, both 700 and 88% width.
- H1 30px, H2 21px, both 700 with -0.015em tracking. Headings use `text-wrap: balance`.
- H3 15px, 600, in `muted`.
- Body 16px / 1.45, small 13.5px, tiny 12px.
- Buttons 16px, 600.

## Layout

- The app is a single column capped at 720px and centred.
- Page padding is 16px. Scroll content clears the top bar by 66px and the tab bar by 112px, plus the device safe areas, so content can scroll under both glass layers.
- Cards stack with a 10px gap in lists and 12px in a stack. Chips wrap with an 8px gap.
- The key figures of a screen sit in one card divided by 1px hairlines: two across on a phone, four across from 520px.
- Row links inside a card are separated by a hairline and have a 48px minimum height.
- Navigation is a floating glass tab bar of five icon-only tabs (Home, Routes, Sessions, Health, More) with a separate round add button beside it. Each tab has its own hold icon, and the bar shows icons only, so each button carries an `aria-label`.

## Elevation & Depth

Depth comes from layers and blur, not from shadows on cards.

- **Cards** have no border and no shadow. They sit on the wash.
- **Glass layers** use `backdrop-filter: blur(14px to 24px) saturate(1.7 to 1.8)`, a vertical gradient fill from white at about 9 to 11% to 2 to 3%, and a 1px light top edge made with `inset 0 1px 0 rgba(255,255,255,0.2)`.
- **Top bar**: dark gradient (rgba 9,12,15 from .5 to .18), blur 22px, saturate 1.7, hairline below.
- **Tab bar**: `glass-fill` at 90%, blur 14px, a 1px white-8% border and `0 8px 24px rgba(0,0,0,0.45)`. The active tab is one capsule, white at 13% with an inset top highlight, that slides under the icons.
- **Sheet**: `sheet` colour, 30px top radius, `0 -16px 48px rgba(0,0,0,0.6)`, over a `scrim`. Its header is glass (blur 24px) and the body scrolls underneath it.
- **Toast**: glass pill, blur 24px, with an inset top and bottom edge and `0 12px 32px rgba(0,0,0,0.5)`.
- **Primary and add buttons** carry an inset white top edge and a soft drop shadow so they read as lit objects.

## Shapes

- Pills (999px) for buttons, chips, segmented controls, the tab bar and the toast.
- 26px for cards and the tile block, 24px for route cards, 30px for the sheet top, 20px for photos and chat bubbles, 16px for inputs and thumbnails.
- Chat bubbles keep a 6px corner on the speaker's side.
- Holds are hand-drawn organic shapes in a 48 by 40 box (jug, pinch, sloper, edge, crimp, pocket). Hold-shaped dots (`55% 45% 60% 40% / 60% 50% 50% 40%`, rotated -14deg) mark colours in lists.

## Components

### Buttons

- One chalk-white button per screen: `button-primary`, 50px high, 16px / 600, pill.
- Small buttons are secondary by default: `panel-raised` fill, 38px high. Inside a sheet the fill is white at 12%.
- Ghost buttons are transparent with a white-14% border. Green and danger variants exist for send and delete.
- Pressed state: `transform: scale(.97)`, 120ms. Cards and the hero scale to .985 and step up to `panel-raised`.
- Disabled is 45% opacity.

### Cards and tiles

- `card`: `panel`, 26px radius, 18px 20px padding, no border.
- `alert` and `ok` cards add a 3px inset stripe on the left in warning or success.
- Route card: a 60px thumbnail (16px radius), title, and the grade badge on the right, in a three-column grid with a 14px gap.
- Hero: a large 52px figure on the left and a progress ring on the right. The ring has a 9px stroke, a white-10% track and a green arc for the share of tries that were sends.
- Weekly capsules: 13px wide rounded bars in `focus`, with the day label below and today's label in `focus` and bold.

### Controls

- Inputs: 48px high, `canvas-deep` fill, 1px `hairline` border, 16px radius. Checkboxes and ranges use `ink` as the accent.
- Segmented control: pill track with 3px padding, the selected segment is `ink` on `canvas`.
- Filter chips: 40px high, `panel-raised`, selected is `ink` on `canvas`.
- Microphone button inside an input: 38px circle, red and pulsing while recording.

### Sheets

Sheets slide up, follow the finger when dragged down, and close by the grabber, the back button or the close button.
The grabber is 40 by 5px at white 32%, and turns `focus` blue while dragging.
The close button is a 36px glass circle with a 6px larger invisible hit area.

### Photo and map

- Photo wrap: 20px radius on black, pinch zoom and pan, rings keep their size while zooming.
- Map controls are 36px glass circles (blur 6px, white-22% border) in the corner.
- Dark mode of a map image is made with an invert and hue-rotate filter.

## Motion

- Tab capsule slides with `cubic-bezier(.32,.72,.24,1)` over 320ms.
- Press feedback 120ms, colour changes 150ms, toast fade 200ms.
- A grade that is being worked out pulses its hold between full and 35% opacity every 1.2s.
- The recording mic pulses a red ring outwards every 1.2s.
- `prefers-reduced-motion` turns all animation and transitions off, and every motion has a static state.

## Do's and Don'ts

### Do

- Keep chalk white as the only primary and use colour only for holds, grade tiers and the three meanings.
- Make every floating layer glass, and let content scroll under it.
- Keep touch targets at 44px or more: buttons 50, small buttons 38 with a larger hit area, tabs 50 by 44, add button 56.
- Give each section its own wash and keep the content cards the same.
- Show an estimated grade with a dashed outline and a tilde, and a range under it when the estimate is a band.

### Don't

- Don't add a brand colour, a gradient button or coloured headings.
- Don't outline cards or give them drop shadows.
- Don't use glass for cards or lists, because text on blur loses contrast.
- Don't use green, amber or red decoratively.
- Don't use more than one chalk-white button on a screen.
- Don't use emoji. Icons are drawn holds and simple line icons.

## Responsive Behavior

- The design is phone-first at 360 to 430px and caps at 720px on larger screens.
- The tile block is two across below 520px and four across above it.
- The glass bars respect `env(safe-area-inset-*)`, and the page scroll container pads for them.
- Photos scale to the column width with a 70vh height cap.

## Iteration Guide

1. Start from the surfaces: canvas, panel, panel-raised, in that order of depth.
2. Add the section wash for the page, then the cards.
3. Add the glass layers last and check that text under them stays readable at the top and bottom of the scroll.
4. Check every colour on the screen against the rule that colour means a hold, a grade or one of three meanings.
5. Check one chalk-white button per screen.

## Known Gaps

- This file was written from the app's `index.html` tokens, `css/theme.css` and `js/holds.js` on 2026-12-18. Component sizes in `ui-routes.js` and `ui-health.js` were not read in full.
- The app has no light theme.
- Archivo loads from Google Fonts, so the first paint depends on the network. The fallback stack is the system UI font.
- The hold tier bands and colours are a judgement and not a standard, and the Superblock gym map is not part of this system.
- "One UI" and "liquid glass" describe the look the author asked for. The file does not claim to reproduce any vendor's specification.
