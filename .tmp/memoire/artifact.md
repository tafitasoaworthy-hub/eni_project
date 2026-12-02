# Mémoire L3 — artifact record

## Template
- Source: `Memoire_M2_ASR_WORTHY.docx`
- SHA-256: `ff5946b13d7ea998fa70766f0d190a5baeea96acc2bbd892f8a71713519a9cd7`
- Observed in Word: A4 portrait; margins approximately left 1.18in, right/top/bottom 0.98in; Times New Roman 12; 1.5 spacing; blue headings; formal cover, CV, contents and lists, three parts, eight chapters, conclusion, references, glossary, annexes.
- Reused as a structural and visual reference only. Its author, project, company, dates, results and jury facts were excluded.

## Content mapping
- Cover: ENI, Licence 3 (user confirmed), ASR, author and two rapporteurs supplied by user; defense date explicitly left to complete.
- CV: only facts read from `Design sans titre.pptx`; portrait from `3229.png`; no contact details invented.
- Main body: project specifics derived from Django models/API, React routes, AI service, GitHub Actions workflow and GKE manifests in the workspace.
- Evidence: production endpoint returned HTTP 502 during preparation; local PostgreSQL was not listening and the browser could not reach Vite. No fabricated application screenshot or test result was inserted. A capture checklist is provided.
- Diagrams: four native UML diagrams (use case, class, sequence, deployment) were edited in Visual Paradigm 17 and exported as PNG with background; the exports replace the four provisional figures in the mémoire. The Visual Paradigm project is `Diagrammes_ENI_ASR_final.vpp`; the four PNG exports in `.tmp/memoire/memoire_assets` are embedded in the Word file. The project remains open in Visual Paradigm, so independent reopen verification is pending.

## Output
- `Memoire_L3_ASR_Tafitasoa_Worthy.docx`
- Word document generated with python-docx, then updated to include a static sommaire. Page numbers should be filled after final pagination.
- Render/visual QA status: blocked: the packaged renderer could not find LibreOffice, and Word reports product activation failure. Inspect every page in a licensed Word installation before submission; the generated PDF and visual pagination could not be confirmed.
- This file is an academic draft. Institutional facts, dates, stage details, screenshots, test evidence and supervisor-approved final content remain to be confirmed.
