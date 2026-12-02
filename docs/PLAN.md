# AItools build plan
Rule from the owner: quality first, 1 hour per tool, 5 phases per tool (spec, engine, UI, hardening, rigorous browser testing last). Order: all 61 PDF tools, then Images, then the other categories.
Done = phase 5 passed (real browser, output verified by an independent parser).

## PDF tools (61): status
- [x] merge-pdf
Remaining, in order: pdf-split, pdf-extract, pdf-delete-pages, pdf-reorder, pdf-rotate, pdf-duplicate, pdf-reverse, pdf-organizer, pdf-compress, pdf-editor, pdf-studio, pdf-annotate, pdf-sign, pdf-redact, pdf-watermark, pdf-page-numbers, pdf-header-footer, pdf-bates, pdf-add-date, pdf-crop, pdf-resize, pdf-margins, pdf-n-up, pdf-booklet, pdf-interleave, pdf-extract-odd-even, pdf-delete-blank, pdf-to-images, pdf-to-jpg, pdf-to-png, pdf-to-webp, pdf-to-text, pdf-to-html, pdf-images, pdf-screenshot, text-to-pdf, markdown-to-pdf, docx-to-pdf, pptx-to-pdf, html-to-pdf, images-to-pdf, pdf-unlock, pdf-protect, pdf-change-password, pdf-restrict, pdf-flatten, pdf-inspector, pdf-remove-metadata, pdf-size-analyzer, pdf-compare, pdf-structure, pdf-page-counter, pdf-page-dimensions, pdf-version, pdf-fonts, pdf-attachments, pdf-color-space, pdf-word-counter, pdf-viewer, pdf-presentation

## Test method
tests/cdp.js drives headless Chrome over CDP: sets files on the real file input, clicks the real UI, reads the output, then qpdf --check, pdfinfo and pypdf verify it independently.
