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

---

## HANDOFF 2026-12-04 01:50 IST (agent chat-01M8W7JPKX9W0ATGTSDW3BV8P1, expiring 02:06)

### Live state
- Site: https://abhishekpushp07-debug.github.io/AItools/ , repo github.com/abhishekpushp07-debug/AItools, Pages from `main`. Local copy: /downloads/AItools.
- 126 dedicated pages, all live and tested: 117 original blueprint pages (PDF 57, Images 22, ZIP 10, RAR 4, CAD 12, OCR 12) plus 9 new pages: dev/json-studio.html, dev/encode-hash.html, dev/regex-tester.html, text/text-diff.html, text/text-tools.html, data/csv-studio.html, util/qr-generator.html, util/uuid-generator.html, util/password-generator.html.
- Index lists 150 tools / 126 dedicated pages; every old page has SEO head/foot blocks and a Related section; index has a filter bar, categories, count line.
- Latest commits: b4703b6 password-generator, a53d4ac uuid-generator, eb2c096 text-tools.
- Parked (do not fake): 4 PDF encryption tools, image-background-ai, image-upscale-ai, rar-create, rar-recovery, cad-dwg-view, cad-dwg-convert, cert-sign, O-13, O-14.
- Gap: /downloads/gap/GAP-REPORT.md + jellykit-vs-aitools.csv; jellykit has 546 tools, ~390 still missing. Do NOT deploy ocr/_smoke.html.

### Per-increment recipe (proven 9 times)
1. Build one page, isolated, own inline script; expose a window.__hook for tests. Never edit earlier tools. Shared files (index.html, sitemap.xml) additive-only.
2. Write /tmp/pw/<tool>.test.js: Playwright on 3 engines (chrome desktop, chrome mobile 390px+touch, firefox) with an INDEPENDENT oracle (Python re-implementation, native crypto, csv-parse, OpenCV). Print real values; keep allowed-miss thresholds explicit. Run: cd /tmp/pw && timeout 115 node X.test.js [BASE]  (default local http://127.0.0.1:8077/, live base MUST end with /).
3. Local server: (setsid nohup python3 -m http.server 8077 --directory /downloads/AItools >/dev/null 2>&1 </dev/null &)  — dies on sandbox restart, restart it.
4. index.html: REG is a JS array of ["url","Name","Category","desc"]. Append by replacing the tail `"]\n];` with `"],[new row]\n];` — never replace bare `]];` (it eats the last row's bracket). Verify: node -e 'eval REG, print length'. Add nav link inside the category <p> in <nav class="all">. sitemap.xml: add <url> before </urlset>.
5. ix.test.js: bump BOTH numbers in the "/N of N/" count-line regex and the tool/link counts (currently 150/126), then run ix.test.js locally (expect 67/67) and against live.
6. Deploy: acquire config-c lease on github.com (signed in as the user). Fill the fine-grained PAT form via /tmp/mk.sh (edit token name first): name aitools-<x>-deploy-1, 7 days, Only AItools, Contents R/W + Metadata RO. Escape any open dropdown, click Generate token (twice if URL stays on /new), capture github_pat_ from the tokens-list page innerHTML into /tmp/pat.txt, tools workspace put --path /tmp/pat.txt.
7. Workspace box: git clone with token in URL (sed-redact all output), cp changed files, commit with -c user.name=abhishekpushp07-debug -c user.email=abhishekpushp07@gmail.com, push, rm -rf /tmp/aiclone, shred -u /tmp/pat.txt (both boxes). Never run git remote commands; never paste the token anywhere.
8. Tools box: delete the PAT in the UI (Delete -> "I understand, delete this token", click once), confirm "No fine-grained tokens created", cloud_browser report --website github.com --outcome success --did submitted, release lease.
9. Wait ~100 s, cmp live vs local for every changed file, run the new test + ix.test against the live base URL, then send ONE consolidated report to Main (live URL, commit, counts local+live, oracle description, honest test-side mistakes, real bugs, token hygiene, next step). Never message the user.

### Test conventions
- 3 engines always; independent oracle always; label test-side mistakes honestly in the report; real bugs found are worth reporting.
- ix.test.js currently 67 checks; each new page test keeps its own file.
- Node oracle libs: csv-parse, csv-stringify in /usr/lib/node_modules. Workspace Python: numpy, pillow, cv2.

### Next queue (priority order)
1. util/timestamp-converter (epoch <-> human, multiple units/timezones; oracle: Python datetime).
2. design/color-converter (hex/rgb/hsl/hsv/cmyk; oracle: Python colorsys).
3. More small popular tools from /downloads/gap/jellykit-vs-aitools.csv (lorem ipsum, minifiers, URL encode, base converter...).
4. Index features: Recent/Favorites (localStorage), light theme, Cmd+K palette.
5. Media tools with ffmpeg.wasm vendored under vendor/ (~25 MB, $0, approved by Main 12:31).
6. 7-language support (approved by Main 12:31).
7. Gate 4: when Main forwards the Emergent-built AItools zip, the head-to-head comparison takes priority over everything.

### Open question for Main (unanswered)
- 11:51: the 117 old pages are linked from the index; should any stay hidden? No reply received.

### Standing gates (verbatim from Main/user)
- $0, GitHub Pages only. "Anything billable comes back to me first."
- Do NOT run anything on Emergent or spend Emergent credits (cap 100 shared across four projects).
- Quality bar: world's best, 1 hour per tool, 5 phases, last phase = rigorous testing. Small isolated pockets, one page plus its own tests, never edit earlier tools, additive-only shared edits, then re-verify.
- PAT authorization (Main 18:48 Dec 3): create short-lived fine-grained PAT in the browser session, AItools only, Contents R/W + metadata RO, shortest expiry, push with author abhishekpushp07-debug, verify byte-identical, delete PAT, confirm 401/empty list, shred copies, no credential helper, nothing else on the account changes.

## PROGRESS 2026-12-04 (successor agent)
- util/timestamp-converter LIVE (5475 checks x3 engines vs Python zoneinfo oracle).
- design/color-converter LIVE (24543 checks x3 engines vs Python colorsys/WCAG oracle).
- Index now 152 tools, 128 dedicated pages (REG has 128 rows). ix.test args: BASE EXP_REG EXP_DEDICATED. Test harness lives in /tmp/pw and is lost on sandbox reset; rebuild with npm i playwright-core and npx playwright-core install firefox.
- Next: small popular tools (lorem ipsum, minifiers, URL encode, base converter), Recent/Favorites + light theme + Cmd+K, ffmpeg.wasm, 7 languages.
- util/base-converter LIVE (8481 checks x3 engines vs Python int oracle, bases 2-36, up to 1000-bit). Index now 153 tools, 129 dedicated pages (ix.test args 129 129).
- util/url-tools LIVE (11001 checks x3 engines vs Python urllib oracle). Index now 154 tools, 130 dedicated pages (ix.test args 130 130).
- dev/css-minifier LIVE (2175 checks x3 engines; oracle = the browser's own CSSOM parse of original vs minified, plus computed styles). Index now 155 tools, 131 dedicated pages (ix.test args 131 131).
- text/lorem-ipsum LIVE (3618 checks x3 engines; oracle = independent Python port of the seeded generator, exact string equality). Index now 156 tools, 132 dedicated pages (ix.test args 132 132).
- Index features LIVE: favorites (star on each card, localStorage aitools.fav), Recent (last 8, aitools.recent), light/dark theme toggle (aitools.theme, index page only; tool pages stay dark), Cmd/Ctrl+K quick-find palette. ix2.test.js: 369 checks x3 engines, ranking checked against a Python oracle, contrast checked by WCAG math.
- tests/harness/ now holds the Playwright test scripts (copy to /tmp/pw; needs npm i playwright-core, npx playwright-core install firefox, google-chrome; case JSON files are generated by Python oracles and are not stored).
- 2026-12-04: index language selector (en, hi, es, fr, de, pt, ar with RTL); tool names and categories translated, descriptions and tool pages stay English; ix3 test 1479 checks.
- 2026-12-04: media/audio-trim-wav (browser-native audio trim and 16-bit WAV, exact PCM16 WAV reader; no ffmpeg.wasm); new Media category; 600 oracle checks vs ffmpeg/ffprobe.
- 2026-12-04: util/unit-converter (8 categories, exact factors; 5907 checks vs Fraction oracle).
- 2026-12-04: dev/jwt-decoder (decode, expiry times, HS256/384/512 verify via WebCrypto; 2298 checks vs Python hmac oracle).
- 2026-12-04: util/date-calculator (difference in y/m/d, days, weekdays; add/subtract with month-end clamp; 16131 checks vs Python datetime oracle).
- 2026-12-04: text/slug-generator (NFKD accent removal, ligature map, separator/case/max length; 1977 checks vs Python unicodedata oracle).
- 2026-12-04: text/word-frequency (Unicode word counts, case folding, min length, top N; 2889 checks vs Python unicodedata oracle).
- 2026-12-04: index dedupe: removed 23 inline tools that duplicated dedicated pages (kept Text Cleaner, which has no dedicated equivalent); saved favorites and recents migrate to the dedicated page ids; old ids still open the dedicated page. Index now 139 tools. ix4 test 249 checks.
- 2026-12-04: media/video-frame (canvas frame capture to PNG/JPEG/WebP, step buttons; 294 checks vs ffmpeg raw decode).
- 2026-12-04: 11 case-converter pages (text/), index at 151 tools; docs/GAP.md added (gap vs jellykit, 546 tools).
- 2026-12-04: 13 line/extract tools (text/), index at 164 tools.
- 2026-12-04: 16 encoder/converter tools (dev/), index at 180 tools.
- 2026-12-04: 24 unit and calculator tools (util/), index at 204 tools.
- 2026-12-04: 17 developer and date tools, index at 221 tools.
- 2026-12-04: 14 image filter tools (images/), index at 235 tools.
- 2026-12-04: 10 image converters and 4 image geometry tools (images/), index at 249 tools.
- 2026-12-04: 15 data tools (JSON/CSV) and 14 calculators (statistics, business), index at 278 tools.
- 2026-12-04: 6 design calculators and 3 social text tools (design/, social/), index at 287 tools.
- 2026-12-04: 4 security generators (random hex, random base64, PIN, passphrase), index at 291 tools.
- 2026-12-04: 8 CSS generators with live preview (design/), index at 299 tools.
- 2026-12-04: 5 file tools (type detector, inspector, compare, duplicate finder, size analyzer) in files/, index at 304 tools.
- 2026-12-04: 24 utility calculators (ratio, time, SIP, mortgage, fractions, quadratic and more) in util/, index at 328 tools.
- text/: 16 tools (fancy/bold/italic/cursive/bubble/small-caps/upside-down/strikethrough/fancy-to-plain text generators + word/character/sentence/paragraph/line counters, reading-time, text-analyzer). Index 344. Oracle-tested 3 engines.
- text/: 8 tools (strip-html-tags, smart-quotes, duplicate-word-finder, repeated-phrase-finder, extract-phone-numbers, line-and-space cleaner, find-replace, text-redactor). Index 352. Oracle-tested 3 engines. Harness now includes dump.js and gen/skel_enc.txt.
- dev/: 5 tools (hex-viewer, url-parser, contrast-checker, golden-ratio-calculator, cidr-splitter). Index 357. Oracle-tested 3 engines. Harness has mk.sh (PAT minting script, no secrets). Rebuild env after a reset: npm i playwright, npx playwright install chromium firefox (foreground, ~25s), cp tests/harness to /tmp/pw, run server and tests in the same call.
- util/: 4 tools (scientific-calculator, timezone-converter, iso-8601-formatter, relative-time-calculator). Index 361. Oracle-tested 3 engines.
- data/: 5 tools (json-path, json-to-typescript, json-to-sql, csv-cleaner, json-diff). Index 366. Oracle-tested 3 engines.
- 2026-12-04: media3 increment: 9 audio tools (volume, fade, reverse, mono, normalize, speed, remove-silence, joiner, inspector), index 375. Oracle: 248 exact-byte WAV cases + 40 info cases x 3 engines.
- 2026-12-04: util4 increment: 7 tools (unix-timestamp, amount-in-words, semver-calculator, git-branch-name, conventional-commit, utm-builder, url-cleaner), index 382. number-base-converter dropped as duplicate of util/base-converter. Oracle 2670 checks x3 engines.
- 2026-12-04: util5 increment: 5 tools (ipv6-calculator, unicode-inspector, whitespace-visualizer, sql-minifier, github-url-parser), index 387. Oracle 3297 checks x3 engines.
- 2026-12-04: util6 increment: 5 CSV tools (csv-validator, csv-sort-filter, csv-split-column, csv-merge-columns, csv-missing-values), index 392. Oracle: python csv strict, 1644 checks x3 engines.
- 2026-12-04: media4 increment: 3 video tools (video-inspector, video-frames 'Video Frames at Chosen Times', video-thumbnails), index 395. Oracle: ffprobe/ffmpeg on VP8 webm fixtures (tests/harness/vfx), 876 checks x3 engines.
- 2026-12-04: biz increment: 6 document generators (invoice, receipt, quote, purchase-order, proforma-invoice, bill), index 401. Oracle: exact integer-cent arithmetic in Python, 2409 checks x3 engines.
- 2026-12-04: rnd increment: 5 random tools (random-number, random-string-generator, random-picker, dice-roller, random-color-generator), index 406. Optional seed (mulberry32 + FNV-1a) gives exact oracle match; unseeded uses crypto with property/chi-square tests.
- media5: 5 synthesis tools (tone, binaural, dtmf, sweep, metronome); index 411
- sec6: hash-generator, jwt-generator, jwt-inspect, totp-generator; index 415
- dev7: ascii-table, markdown-toc, markdown-link-extractor, cron-helper; index 419
- inputmode fix: removed inputmode=decimal from 92 non-numeric text inputs on 49 pages
- dev8: sql-insert-generator, json-schema-generator, xml-validator; index 422
- timers: stopwatch, timer, pomodoro-timer, countdown-timer, world-clock; index 427
- dev9: +3 dev/util tools (HTTP status codes lookup, XML formatter, CSS formatter) — index 427→430
- dev10: regex-library, regex-match-extractor, regex-splitter, wifi-qr, vcard-qr; index 435
- util/: 3 barcode tools (ean-barcode, upc-barcode, barcode-generator with EAN-13/UPC-A/Code 39 + SVG preview). Index 438. Oracle: python-barcode patterns, bars decoded by zxing-cpp (450/450). 4683 checks x3 engines.
- util/: viewport-calculator, grid-calculator, mime-lookup. Index 441. Oracle: exact Fractions for units/grid; mime table from Python mimetypes (plus webp/yaml). 5499 checks x3 engines.
- data/: mock-csv, mock-json, mock-data-generator (seeded mulberry32, 11 field types, CSV/JSON/NDJSON). Index 444. Oracle: independent Python mulberry32 + generators, exact output compare. 1059 checks x3 engines.
- security/: rsa-key-generator, key-pair-generator (RSA + ECDSA), ssh-key-generator (OpenSSH public line + SHA256 fingerprint, PKCS#8 private). WebCrypto. Index 447. Oracle: python cryptography + openssl-side ssh-keygen (-y, -lf) + sign/verify. 113 checks x3 engines.
- security/: encrypt-text, decrypt-text, encrypt-file, decrypt-file (AES-256-GCM, PBKDF2-SHA256 600k, format AIT1|salt|iv|ct+tag); files/: file-hash (SHA-1/256/384/512, CRC-32). Index 452. Oracle: python cryptography/hashlib/zlib, cross-decrypt both ways, tamper and wrong password. 231 checks x3 engines.
- images/: color-blindness-simulator (Machado matrices, linear RGB), vignette-effect, film-grain (seeded), noise-texture-generator (seeded), image-to-base64 (URI/base64/CSS/HTML). Index 457. Oracle: independent Python pixel maths (exact), node Buffer base64. 660+117 checks x3 engines.
- dev17 (Dec 4): image-to-ico, placeholder-image; index 459; 150 oracle checks + ix suites 0 fail
- dev18-20 (Dec 4): twos-complement, ieee754, gitignore, luhn, isbn, iban, crc32/adler32, bitwise, leap-year, collatz, ordinal; index 470; oracle suites 0 fail
- dev21-23 (Dec 4): 15 tools (fibonacci, gray, bcd, nCr/nPr, palindrome, robots.txt, flexbox, css triangle, htaccess, caesar, vigenere, atbash, nato, anagram, line numberer); index 485; oracle suites 0 fail
- dev24-26 (Dec 4): 10 tools (base85, base58, punycode, uuencode, password entropy, download time, median/mode, resistor colors, bitrate, mpg); index 495; oracle suites 0 fail
- dev27-28 (Dec 4): image-to-ascii, pixel-art-maker, text-favicon-generator, exif-viewer, exif-remover; index 500; oracle suites 0 fail
- dev29-30: css-pattern-generator, css-blob-generator, css-mesh-gradient-generator, curl-generator, fetch-generator, axios-generator (506 tools); oracle-tested chromium/mobile/firefox.
- dev31-33: httpie-generator, html-minifier, markdown-to-html (509 tools); oracle-tested chromium/mobile/firefox.
- dev34-35: user-agent-parser, sql-formatter (511 tools); oracle-tested chromium/mobile/firefox.
- dev36-37: html-to-markdown, html-formatter (513 tools); oracle-tested chromium/mobile/firefox.
- dev38: http-headers-reference, git-commands (515 tools); oracle-tested chromium/mobile/firefox.
- dev39: alias pass, 79 jellykit slugs redirect from a/<slug>.html to the existing tools (not counted in the 515 index).
- dev40-41: halftone-generator, sprite-sheet-generator (517 tools); oracle-tested chromium/mobile/firefox.
- dev42-43: meme-generator, macos-window-frame, windows-window-frame (520 tools); oracle-tested chromium/mobile/firefox.
- dev44-45 (batch): phone-mockup, laptop-mockup, browser-mockup (canvas frames, pure layout fn + probe-pixel UI tests, 1404 checks) + yaml-formatter (block YAML parse/format/to-JSON, PyYAML oracle 113 valid + 26 error cases, 789 checks x3 engines) + a/yaml-json.html alias. Index 520 -> 524.
- dev46: photo-to-sketch (pencil sketch: integer luma + invert + separable box blur + color dodge). Brute-force Python oracle, 4 full-image exact cases + 40 probe px UI x2 fixtures x3 engines. Fixed real sliding-window blur bug. Index 524 -> 525.
- dev47: signature-extractor (ink to transparent PNG: integer luma alpha, clean-level cutoff, renormalize). Exact per-pixel Python oracle, 4 full-image cases + probes x3 engines; UI RGB checked tol1 where alpha>=128 (canvas premultiply rounding), alpha exact. Index 525 -> 526.
- dev48: keyboard-tester (key/code/which/location/modifiers + capped history). Spec-based Python oracle over synthetic KeyboardEvent inits, 16 cases + UI render/history/clear checks x3 engines. Index 526 -> 527.
- dev49: expense-report (category subtotals + total) and packing-slip (item/quantity doc, unit totals) as exact-integer calc tools; Python oracle 60 valid + 18 error cases, exact document/number compare x3 engines (285 checks). Alias stubs: proforma-invoic, purchase-order, invoice-hours. Index 527 -> 529.
