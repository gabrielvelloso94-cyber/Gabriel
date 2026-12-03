# Pinpoint Cafe — Operations Manuals

Three A4 manuals that standardize how every Pinpoint Cafe location runs, in the café's own
visual identity. Each document is one JSON file in `data/`; one script builds them all.

| Document | Data | Output |
| --- | --- | --- |
| Coffee Bar Standards | `data/coffee-bar.json` | `dist/Pinpoint-Cafe-Coffee-Bar-Standards.pdf` |
| Food, Açaí & Smoothies | `data/kitchen.json` | `dist/Pinpoint-Cafe-Kitchen-Standards.pdf` |
| Operations & Organization | `data/operations.json` | `dist/Pinpoint-Cafe-Operations-Organization.pdf` |

## Build

```bash
python3 pinpoint/build/generate.py              # all documents: HTML + PDF
python3 pinpoint/build/generate.py kitchen      # one document
python3 pinpoint/build/generate.py --html       # HTML only
```

Needs Python 3, Node with Playwright (`build/render.js` prints the PDF and adds the running
footer with page numbers) and `pdfunite` (poppler). The cover prints without a footer.

## Brand system

Taken from pinpoint-cafe.com:

| Element | Value |
| --- | --- |
| Logo | Black map pin with a coffee cup (`assets/brand/pin-black.png`, white version for dark backgrounds) |
| Wordmark | "PINPOINT **CAFE**" set in Raleway, regular + bold, wide letter-spacing (the site sets it the same way) |
| Headings | Raleway, light and letter-spaced uppercase |
| Body | Jost (stand-in for the site's Avenir Light) |
| Colors | Ink `#1a1a1a`, white, mist `#f1f1f1`, slate `#607980` / `#405155`, slate-soft `#e1eff2` (site theme colors) |
| Photos | `assets/photos/`, from the website. Açaí and avocado photos are cropped above the site's text overlay |

## Content blocks

A document is `chapters[]`, each `{ title, subtitle, photo?, blocks[] }`. Block types:
`prose`, `table` (with or without `headers`), `steps`, `list`, `checklist` (`groups`),
`callout` (`kind`: `tip` | `warning`), `stats` (big numbers), `cols` (two columns of blocks),
and `recipes` — one card per item with `build` (component + amount, or one amount per size
when the block has `sizes`), `steps`, `finish`, `allergens`. Text supports `**bold**`.

## Status

The website has no menu, so **all recipes, portions, prices-free specs and shelf lives are
standard reference defaults**, not Pinpoint's confirmed numbers. To confirm with the team:
espresso recipe (18 g → 36 g, 25–30 s), syrup pumps, cold brew batch, the açaí base, every
food and smoothie card, the menu items themselves, the prep list shelf lives, the cleaning
days and the inventory items/pars. Edit the JSON and rebuild.
