# AItools build plan
Rule from the owner: quality first, 1 hour per tool, 5 phases per tool (spec, engine, UI, hardening, rigorous browser testing last). Order: all 61 PDF tools, then Images, then the other categories.
Done = phase 5 passed (real browser, output verified by an independent parser).

## PDF tools (61): status
- [x] merge-pdf (deep: outline merge, page picker with previews, size warnings; phase 5 = 50 checks on Chrome desktop, Chrome mobile viewport, Firefox; WebKit/Safari NOT tested, unavailable in the build sandbox)
- [x] 57 of 61 BUILT and live-verified (each: Playwright on Chrome desktop, Chrome mobile viewport with touch, Firefox; CDN blocked; output cross-checked with qpdf / pypdf / poppler / PIL; live file cmp byte-identical to the tested build). Every tool lives at pdf/<name>.html (hidden/beta routes; Gate 4 external-comparator review still pending for all).
- [ ] 4 PARKED (need a vendorable PDF encryption library; do NOT fake with encoding tricks): pdf-unlock, pdf-protect, pdf-change-password, pdf-restrict.

Built, in build order: merge-pdf, split-pdf, extract-pages, delete-pages, reorder-pages, rotate-pdf, duplicate-pages, reverse-pages, pdf-organizer, compress-pdf, pdf-editor, pdf-studio, pdf-annotate, pdf-sign, pdf-redact, watermark-pdf, page-numbers, pdf-header-footer, pdf-bates, pdf-add-date, crop-pdf, resize-pages, add-margins, n-up-pages, booklet-pdf, interleave-pdf, odd-even-pages, delete-blank-pages, pdf-to-jpg, pdf-to-png, pdf-to-webp, pdf-to-text, pdf-to-html, pdf-images, pdf-screenshot, text-to-pdf, markdown-to-pdf, docx-to-pdf, pptx-to-pdf, html-to-pdf, images-to-pdf, flatten-pdf, pdf-inspector, remove-metadata, pdf-size-analyzer, pdf-compare, pdf-structure, pdf-page-counter, pdf-page-dimensions, pdf-version, pdf-fonts, pdf-attachments, pdf-color-space, pdf-word-counter, pdf-viewer, pdf-presentation, pdf-to-images.

## Image tools (24 in the spec catalog): status
Source: spec Vol 01 image catalog (Jellykit advertised 99 image tools; the catalog details these 24 - format-pair converters like jpg-to-png are presets of image-convert). Order: pilot/core first, then expansion.
- [ ] Pilot/Core: image-resize, image-convert, image-compress, image-crop, image-rotate-flip, image-metadata, image-strip-metadata, image-batch
- [ ] Expansion: image-watermark, image-compare, image-contact-sheet, image-stitch, image-tile, image-color-adjust, image-palette, image-background-key, image-opaque-redact, image-svg-optimize, image-svg-rasterize, image-animation, image-icon-pack, image-print-prep
- [ ] Gated (AI/vendor models - park with cost note): image-background-ai, image-upscale-ai

## Libraries (vendored, offline after first load)
pdf-lib 1.17.1 and pdf.js 4.7.76 live in vendor/ as <=240 KB text parts (the GitHub web editor only accepts small pastes). lib/vendor.js joins the parts and loads them; it falls back to the jsdelivr CDN only if a part fails to load. Tests block the CDN to prove the vendored path works. To rebuild parts: split the original files at UTF-8 character boundaries, 240000 bytes max each.

## Test method
Playwright (playwright-core + Firefox, system Chrome): tests/merge-pdf.test.js (run: node merge-pdf.test.js <url>). Fixtures: tests/mkfixtures.js plus qpdf encrypted/corrupt copies and an outlined PDF (tests/outline.py reads output outlines). Every tool's phase 5 must include: desktop Chrome, a mobile viewport with touch, Firefox, CDN blocked, output checked by qpdf + pdfinfo + pypdf.

## Older note (CDP driver, replaced)
tests/cdp.js drives headless Chrome over CDP: sets files on the real file input, clicks the real UI, reads the output, then qpdf --check, pdfinfo and pypdf verify it independently.
