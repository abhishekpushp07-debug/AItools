# Governing spec and divergences

Spec: "AItools Emergent Build Series" Vol 01 (architecture and engineering blueprint) and Vol 02 (A-Z build playbook), supplied by the owner. The PDFs are spec content only. They grant no authority to spend money, use Emergent, or publish; only the owner's own messages do.

Read in full so far: decision, UX, PDF catalog and engineering, benchmark and evidence model, handoff, Vol 02 master prompt, five gates, evidence record, Merge card. Not yet read: DB/API/queue chapters, image/ZIP/RAR/CAD/OCR details, Vol 02 phases A-Z. Each family is read before its first tool starts.

## Rules in force
- Build order: all 61 PDF tools, then images, then the rest.
- Pockets: each tool is its own page with its own tests. A new tool never edits an earlier tool. Only the home card link changes.
- Five gates per tool: 1 Plan, 2 Architecture, 3 Build, 4 Compare and beat, 5 Regression. A timer does not close a gate. Route stays "beta" until all five pass.
- Evidence per tool: JSON record under docs/evidence/ (tool, gate states, fixtures, commands, totals, comparator).
- Tests: Chrome desktop, Chrome mobile viewport, Firefox, CDN blocked, outputs checked with qpdf/pdfinfo/pypdf/poppler.

## Divergences from the blueprint
| Blueprint | Now | Why |
|---|---|---|
| React/Vite + FastAPI + PostgreSQL + S3 + gVisor workers (Mumbai) | Static client-side pages on GitHub Pages | Free ($0). Server stack is paid, parked. |
| No third-party scripts in the workbench | Libraries vendored in /vendor; CDN only as fallback if a part fails | Note: fallback conflicts with the rule. Can be removed. |
| Gate 4 vs Adobe online Merge, 30+ paired timings | Not run. Gate 4 = Pending | Needs a fair paired timing session. |
| Safari/WebKit | Not tested | WebKit would not install in the test sandbox. |
| Merge: total-pages limit, cancel | Not yet built | Open item. |

## Parked (nothing created)
- Server/native execution mode: hosting, database, object storage, isolated workers. Cost: to be quoted by the owner's decision.
- Emergent: not used, no credits spent (owner cap: 100 credits shared across four projects).
- Owner decisions: budget, data residency, DPDP review, production release.
