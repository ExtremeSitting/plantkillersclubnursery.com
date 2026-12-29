# Artist's brief: QR code with the Plant Killers Club Nursery logo

Make a QR code that opens **https://www.plantkillersclubnursery.com/** when scanned, with the nursery's round logo set in its centre. It will be used on printed material (seed packets, labels, signs, cards) and on screens, so it has to scan reliably at small sizes and from ordinary phone cameras.

Reliability comes first. Where this brief says "must", the reason is scanning: a code that looks good but fails on some phones can't be used.

## What you're given

**Logo:** `android-chrome-512x512.png`, 512 × 512 px, a round green badge with a white skull-pot and wilting plant, on a transparent background. This is the reference icon. Use it as supplied: don't redraw, recolour, crop or restyle it.

**Note on the logo file:** the two soft white marks on either side of the pot are slightly blocky at full size. Leave them as they are. If they look rough at your largest output size, tell us rather than fixing them, and we'll supply cleaner artwork.

## The code

- **Content:** exactly `https://www.plantkillersclubnursery.com/`, which is 40 characters, with `https`, `www` and the trailing slash. Copy and paste it. Don't retype it.
- **Static code only.** Encode the address directly in the code. Don't use a URL shortener, a redirect, or a "dynamic QR" or tracking service: if that service changes or closes, every printed code breaks.
- **Error correction: level H** (highest, about 30% recovery). This is what lets the code still scan with the logo covering its centre. Lower levels are not acceptable.
- **Size of the grid:** at level H this address should produce **version 5, 37 × 37 modules**. If your generator produces a larger version, check that the content has no extra characters.
- **Modules:** plain **square** modules and the standard square corner markers (the three large squares). Don't use dots, rounded modules, gradients, patterns or decorative corner markers. They make the code harder to read on older phones and in poor light.

## Colour

- **Modules:** the logo's green, **#2c6302**, which is also the website's accent colour, on a **white (#ffffff)** background. That pairing has about 7.5:1 contrast, which scans well.
- **Never invert it.** Always dark modules on a light background, never light modules on dark.
- **No transparent background** in the main deliverables. A transparent code placed on a dark or busy surface stops scanning. The white background is part of the code.

## The logo

- **Position:** exactly centred on the code.
- **Size:** the logo's diameter is **22–25% of the code's width**, measured without the quiet zone. On a 37-module code, that's about 8–9 modules across.
- **Clear space:** surround the logo with a **plain white circle** that extends **at least 1 module** beyond the logo's edge on every side. Remove every module that falls inside that circle completely. Don't leave partly hidden modules showing at the circle's edge.
- **Keep these areas fully clear of the logo and its white circle:**
  - the three large corner squares;
  - the small square near the bottom-right corner (the alignment pattern);
  - the single-module lines connecting the corner squares (the timing patterns);
  - the rows and columns next to the corner squares (format information).

  With the logo centred and at this size, none of these should be touched. Check anyway.
- **Don't add** a shadow, glow, outline or frame to the logo.

## Quiet zone

Leave a **white margin of at least 4 modules** on every side of the code. That margin is part of the code: phones need it to find the edges. Include it in every file, and don't crop it.

## Text

None inside the code. If a caption such as "plantkillersclubnursery.com" is wanted later, it will go below the code, outside the quiet zone, as a separate element.

## Deliverables

| File | Format | Notes |
| --- | --- | --- |
| `pkcn-qr.svg` | SVG | The QR modules and white background as vector shapes; the logo embedded as the supplied PNG. Master for print. |
| `pkcn-qr.pdf` | PDF | Print-ready, the same artwork as the SVG. |
| `pkcn-qr-4096.png` | PNG, 4096 × 4096 px | Large print and signs. White background, quiet zone included. |
| `pkcn-qr-1024.png` | PNG, 1024 × 1024 px | Screens and the web. White background, quiet zone included. |
| `pkcn-qr-black.svg` | SVG | A fallback in pure black (#000000) on white, for one-colour printing, with the logo in its original colours. |

**Pixel alignment:** in the PNG files, every module must be a whole number of pixels, with crisp edges and no blur at module boundaries. Choose a pixel size per module that fits the canvas, and centre the code. If a whole number of pixels per module doesn't fill the canvas exactly, add the remainder to the white margin.

## Testing before delivery

Test each finished file and list the results in your delivery notes:

1. **Exact content.** Decode it with a QR reader that shows the raw text (not just opens it), and confirm it reads exactly `https://www.plantkillersclubnursery.com/`.
2. **Phones.** Scan it with an iPhone's built-in Camera app and an Android phone's camera or Google Lens. It must open the site on the first try.
3. **Small print.** Print it at **2.5 × 2.5 cm (1 × 1 in)**, not counting the quiet zone, on ordinary paper. It must scan from about 20–30 cm away.
4. **Screen.** Display it at 200 × 200 px on a monitor. It must scan from about 30 cm away.
5. **Low light.** Scan the printed copy in dim indoor light.
6. **Both colour versions.** Repeat tests 1–3 for the green and the black versions.

## Check before delivery

- [ ] Encodes exactly `https://www.plantkillersclubnursery.com/`, as a static code with no redirect or tracking service.
- [ ] Error correction level H; version 5, 37 × 37 modules.
- [ ] Square modules and standard corner markers; no styling.
- [ ] Green #2c6302 modules on a white background; no inversion and no transparency. A black-on-white fallback is supplied.
- [ ] The logo is the supplied file, unaltered, centred, 22–25% of the code's width, in a plain white circle at least 1 module wide.
- [ ] The corner squares, alignment pattern, timing patterns and format areas are untouched.
- [ ] A quiet zone of at least 4 modules in every file.
- [ ] Every file in the deliverables table, with crisp, whole-pixel modules in the PNG files.
- [ ] All tests passed, with the results listed in the delivery notes.
