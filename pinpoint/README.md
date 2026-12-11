# Pinpoint Cafe — Operations Manuals

A4 manuals that standardize how every Pinpoint Cafe location runs, in the café's own
visual identity. Each document is one JSON file in `data/`; one script builds them all.

| Document | Data | Output |
| --- | --- | --- |
| Coffee Bar Standards | `data/coffee-bar.json` | `dist/Pinpoint-Cafe-Coffee-Bar-Standards.pdf` |
| Food, Açaí & Smoothies | `data/kitchen.json` | `dist/Pinpoint-Cafe-Kitchen-Standards.pdf` |
| Operations & Organization | `data/operations.json` | `dist/Pinpoint-Cafe-Operations-Organization.pdf` |
| Equipment Maintenance | `data/equipment-maintenance.json` | `dist/Pinpoint-Cafe-Equipment-Maintenance.pdf` |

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

- **Coffee Bar Standards — reviewed and confirmed by the team (Dec 2026).** House rules now in
  it: dose follows the store's basket size, yield always 2 oz, decaf same recipe; 12 oz = 2 pumps / 16 oz = 3 pumps of
  syrup; mocha (regular / white / Mexican) and chai are powders, ¾ scoop (12 oz) / 1 full flat
  scoop (16 oz); matcha 4.5 g to 45 ml water at 170 °F (75 °C), some stores pre-batch; no soy
  milk; house syrups Vanilla, Caramel, Hazelnut, Lavender, Sugar Free Vanilla, Simple Syrup;
  Hot Chocolate = mocha build without espresso; steamed milk always "to fill"; Flat White 8 oz only; London Fog with 1 Earl Grey bag; dirty chai = 1–2 shots on
  request; drip coffee batch 4.5 oz (L) / 2.25 oz (S); iced drinks 16 oz only, cup 75% ice;
  cold brew comes in kegs, on tap. No holding-time rules on the bar.
- **Food, Açaí & Smoothies** and **Operations & Organization** — still standard reference
  defaults (the website has no menu). Every recipe, portion, shelf life, cleaning day and
  inventory item needs confirming with the team. Edit the JSON and rebuild.
- **Equipment Maintenance — draft for team review (Dec 2026).** Equipment confirmed by the
  user: La Marzocco Linea Classic S EE 2 group, Mahlkönig E65S (espresso), Fellow Opus Gen 2
  (decaf). Procedures come from the manufacturers' own documents: the Linea Classic S manual and
  preventive-maintenance checklists and La Marzocco USA's backflush guide (lamarzoccousa.com),
  the E65S grind-by-time operating and software manuals, and Fellow's Opus 2 guide and
  safety & maintenance manual. The E65S weekly deep clean (grind chamber and anti-static flap)
  follows the video the user supplied, Fireheart Coffee's "Mahlkonig E65 and E80 Weekly Clean
  Tutorial" (youtu.be/y-5u1iori6I), transcribed from its captions. House choices still to confirm: cleaner brands (Cafiza / Grindz),
  weekly diffuser-screen soak, weekly Opus burr brushing, technician contact.
