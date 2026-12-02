# AItools build plan
Rule from the owner: quality first, 1 hour per tool, 5 phases per tool (spec, engine, UI, hardening, rigorous browser testing last). Order: all 61 PDF tools, then Images, then the other categories.
Done = phase 5 passed (real browser, output verified by an independent parser).

## PDF tools (61): status
- [x] merge-pdf (deep: outline merge, page picker with previews, size warnings; phase 5 = 50 checks on Chrome desktop, Chrome mobile viewport, Firefox; WebKit/Safari NOT tested, unavailable in the build sandbox)
Remaining, in order: pdf-split, pdf-extract, pdf-delete-pages, pdf-reorder, pdf-rotate, pdf-duplicate, pdf-reverse, pdf-organizer, pdf-compress, pdf-editor, pdf-studio, pdf-annotate, pdf-sign, pdf-redact, pdf-watermark, pdf-page-numbers, pdf-header-footer, pdf-bates, pdf-add-date, pdf-crop, pdf-resize, pdf-margins, pdf-n-up, pdf-booklet, pdf-interleave, pdf-extract-odd-even, pdf-delete-blank, pdf-to-images, pdf-to-jpg, pdf-to-png, pdf-to-webp, pdf-to-text, pdf-to-html, pdf-images, pdf-screenshot, text-to-pdf, markdown-to-pdf, docx-to-pdf, pptx-to-pdf, html-to-pdf, images-to-pdf, pdf-unlock, pdf-protect, pdf-change-password, pdf-restrict, pdf-flatten, pdf-inspector, pdf-remove-metadata, pdf-size-analyzer, pdf-compare, pdf-structure, pdf-page-counter, pdf-page-dimensions, pdf-version, pdf-fonts, pdf-attachments, pdf-color-space, pdf-word-counter, pdf-viewer, pdf-presentation

## Libraries (vendored, offline after first load)
pdf-lib 1.17.1 and pdf.js 4.7.76 live in vendor/ as <=240 KB text parts (the GitHub web editor only accepts small pastes). lib/vendor.js joins the parts and loads them; it falls back to the jsdelivr CDN only if a part fails to load. Tests block the CDN to prove the vendored path works. To rebuild parts: split the original files at UTF-8 character boundaries, 240000 bytes max each.

## Test method
Playwright (playwright-core + Firefox, system Chrome): tests/merge-pdf.test.js (run: node merge-pdf.test.js <url>). Fixtures: tests/mkfixtures.js plus qpdf encrypted/corrupt copies and an outlined PDF (tests/outline.py reads output outlines). Every tool's phase 5 must include: desktop Chrome, a mobile viewport with touch, Firefox, CDN blocked, output checked by qpdf + pdfinfo + pypdf.

## Older note (CDP driver, replaced)
tests/cdp.js drives headless Chrome over CDP: sets files on the real file input, clicks the real UI, reads the output, then qpdf --check, pdfinfo and pypdf verify it independently.
