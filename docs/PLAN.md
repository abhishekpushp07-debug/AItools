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
- dev50: dev/browser-info.html (529->530). UA/platform/vendor/langs/cookies/online/DNT/cores/memory/touch/screen/avail/depth/ratio/viewport/tz/conn table; resize live-updates viewport. Oracle: independently computed expectations vs rendered rows per engine + resize + wrong-kind; 194 checks chrome/mobile/firefox, tamper (screen separator) -> 3 fails. ix suites green at 530.
- dev75: tool descriptions translated into hi, es, fr, de, pt, ar (567 leads) via lib/i18n-desc.js, loaded only for non-English. Index cards, search and tool-page paragraph and meta description use it; English is a strict no-op. Independent oracle tests/harness/dev75_oracle.py + dev75.test.js.
- dev74 tool-page chrome translation (free): lib/pagei18n.js plus one deferred script tag in all 567 tool pages (additive, no-op in English). Translates back link, h1, title, Related/footer links, common buttons/labels/dropzone text in hi, es, fr, de, pt, ar (ar rtl); descriptions and dynamic status text stay English. Tests: dev74_oracle.py (independent HTML parse + i18n names) and dev74.test.js across all pages.
- dev73 translation pass (free): 417 tool names + Business/Social/Files category names now translated in hi, es, fr, de, pt, ar (all 567 REG names, 15 categories, 100% coverage; acronyms kept Latin, no duplicates). Tests: independent Python parse of i18n.js vs REG (dev73_check.py), index UI in chromium+firefox x 6 languages (dev73.test.js 72 checks), ix suites re-run.
- dev72 dev/http-client (free): fetch UI (method, URL, headers, body, pretty JSON, 100k char cap, 20 s timeout). Python oracle for validation/header parsing (200 cases) + a real local test server whose request log is the independent oracle (method/headers/body/UTF-8), status/reason, HEAD, CORS failure, refused, big body, pretty JSON; x3 engines; tamper fails 39. Needs local servers: python3 dev72_server.py 8099 (http, local run) and python3 dev72_server.py 8100 cert.pem key.pem (self-signed https, live run; Chrome needs the LNA/PNA feature flags and Firefox the network.lna prefs set in the test).
- dev71 media/video-compress, video-converter, video-to-gif (free): MediaRecorder bitrate/codec options; GIF from seeked frames with the dev55 palette encoder PLUS the LZW code-width fix; media/gif-maker.html patched the same one-line way on Main OK (it widened one code early so noisy frames decoded broken); regression test in dev71.test.js, dev55 still 240/0. Python oracle (160 cases) + ffprobe/PIL/ffmpeg-frame checks x3 engines; tamper fails 18.
- dev70 media/video-crop, video-rotate, video-speed (free): same canvas+MediaRecorder engine with crop rect, rotation, playbackRate. Python oracle (124 cases) + ffprobe dims/duration + ffmpeg-frame orientation/crop match vs wrong alternatives x3 engines; tamper fails.
- dev69 media/video-trim, video-resize, mute-video, extract-audio (free): canvas + MediaRecorder real-time re-encode to WebM (Firefox audio via captureStream, Chrome via WebAudio). Python oracle for dims/range (120 cases) + ffprobe packet/stream checks on real output x3 engines; tamper fails 15.
- dev68 images/screenshot-studio + images/photo-editor (free): padding/solid-or-gradient background/border composite; brightness/contrast/saturation/grayscale/flip/rotate pipeline. numpy oracle pixel-exact (84 cases + 12 errors + UI file path x3 engines), tamper fails 12.
- dev67 media/webcam-recorder + media/screen-recorder (free): MediaRecorder video; fake camera (Chromium+Firefox) and a canvas stream standing in for getDisplayMedia. ffprobe oracle (video stream/codec/resolution/duration/audio stream), error-name mapping via mocked rejections, tamper fails 18. Real bug: Firefox emits no data for video-only streams with an opus codec string, fixed by picking mime by audio tracks.
- dev66 media/voice-recorder + images/webcam-photo (free): MediaRecorder / getUserMedia, tested on fake media devices in Chromium and Firefox. Oracles: ffprobe (opus stream, packet-derived duration vs shown), PIL (PNG validity/size/non-uniform), numpy exact mirror flip, error-name mapping via mocked rejections; tamper fails 12.
- dev65 images/remove-white-background (Images, free): near-white pixels to alpha 0 with 0-100 tolerance; numpy oracle (192 pixel-exact cases + 9 errors + UI PNG path; alpha exact, RGB where alpha>=128 +-1), tamper fails.
- dev64 dev/html-playground + dev/css-playground + dev/javascript-playground (Developer, free): HTML/CSS in sandboxed iframes (no scripts, CSP); JS runs in a terminable Worker (3 s timeout, infinite loops killed). Oracles: Python html.parser text, hand-derived computed styles (45), node vm console output (29 cases); tamper fails 12.
- dev63 images/svg-tools (Images, free): SVG minifier (comments/metadata/inkscape+sodipodi stripped, blank text dropped, numbers rounded 0-6 dp); ElementTree oracle compares namespace-aware canonical trees (70 cases x3 engines + 12 errors), idempotence, tamper fails 12.
- dev62 design/font-pairing (Design, free): 24 curated pairs, style/mood/search filter, Google Fonts link + CSS; oracle re-implements filter and CSS (pair data is shared), 422 filter + 24 css cases, tamper fails.
- dev61 media/audio-converter + media/audio-pitch (Media, free): WAV out at 8/16/24/32f bit, resample, mono mix; pitch by semitones via resample. numpy oracle, exact byte compare (144 conv + 42 pitch + 12 error cases), tamper fails 9.
- dev60 design/font-inspector (Design, free): TTF/OTF/WOFF name/glyph/weight/table parser; fontTools oracle (13 valid + 9 error cases, exact); tamper check fails 12.
- dev59 images/svg-inspector (Images, free): SVG size/viewBox/element counts/colors/script flag via DOMParser; ElementTree oracle (22 valid + 10 error cases, exact); alias stub a/color-tools -> design/color-converter.
- dev58 media/audio-spectrogram (Media, free): STFT spectrogram PNG; own radix-2 FFT, Hann window, mono mix; fft 256-2048 and hop plan with error cases; numpy rfft oracle (21 STFT cases at 1e-9 relative, 12 plan cases); `__spec` hook.
- dev57 media/audio-waveform (Media, free): waveform PNG from audio; own WAV parser (8/16/24/32-bit PCM + float32) with decodeAudioData fallback; min/max peak buckets; Python wave-module oracle; `__wave` hook.
- dev56 media/gif-frames (Media, free): GIF frame extractor; full JS GIF89a decoder (LZW, GCT/LCT, GCE delays, disposal 1/2/3 compositing, interlace, NETSCAPE loop); per-frame PNG downloads; `__gf.decode` hook; PIL-composited oracle, exact RGBA; alias stub a/gif-maker-media -> gif-maker.
- dev55 media/gif-maker (Images, free): animated GIF from image sequence + video import (sampler, palette, dedup); per-frame delays, loop, resize/crop; pure JS GIF89a encoder (216-color web palette + LZW); decoder-verified via PIL oracle; MP4 import; `__gif` compute (encode/decode/durations).
- dev51: util/random-name.html (530->531). Gender/count/surname/seed; repo fnv+splitmix PRNG, deterministic under seed. Oracle mirrors PRNG, name lists parsed out of the page itself; 48 valid + 13 error cases (21%), exact compare; 219 checks 3 engines; tamper 2 values -> 9 fails. ix suites green at 531.
- dev52: images/image-viewer.html + files/batch-rename.html (531->533). Viewer: zoom fit/25-400%, meta via shared human() byte formatter. Rename: find/replace, prefix/suffix, numbering w/ start, collision _N, per-file download links. Oracle: 50 valid + 17 error cases (25%), exact compare; 318 checks 3 engines; tamper 2 -> 6 fails. ix suites green at 533.
- dev53: dev/code-to-image.html + files/folder-inspector.html (533->535). Code-to-image: declared monospace metric (ceil(0.6*size)) so canvas dims are deterministic; dark/light themes, line numbers, PNG download. Folder-inspector: webkitdirectory stats (count, total, by-extension, largest-5). Oracle: 56 valid + 14 error (20%), exact compare; 282 checks 3 engines; tamper 2 -> 12 fails. ix suites green at 535.
- dev54: images/add-caption.html + images/add-text-to-image.html (535->537). Caption bar (word-wrap, colors) and 7-position outline text overlay; declared text metrics, exact dims/position oracle. Oracle: 55 valid + 15 error (21%), exact compare incl. JS-matching jround. 297 checks 3 engines; tamper 2 -> 6 fails. REAL BUG caught by oracle: trailing-blank strip used shift() not pop() - fixed. ix suites green at 537.
