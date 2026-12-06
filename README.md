# ClearMatter AI

Intake and correspondence triage assistant for a personal-injury law office. Course prototype for CEN 4010 (Final Project).

Repository: https://github.com/BradleyV12/clearmatter-ai.git

## What it does

A law office gets medical records, insurer letters and bills for many cases at once. Staff must find the right case for each one, pull out the facts, and spot conflicts and missing items. This tool does the first pass and leaves every decision to a person.

For each document in a folder it:

1. classifies the document (medical record, insurer letter or bill) and proposes the matter,
2. extracts facts, each with a page number and a quote from the source,
3. checks that every quote really appears on that page (fake quotes are dropped and logged),
4. flags facts that contradict an already approved fact,
5. marks deadlines within 14 days as urgent,
6. puts bad files (duplicate, empty, unsupported, model failure) in an exception queue with a reason,
7. lets a reviewer approve, correct, reject or escalate each fact with one command,
8. prints a chronology from approved facts only, a gap list, and follow-up drafts that are never sent.

Every action goes to an append-only log (`state/audit.log`).

## Important: the AI model is a stand-in

The default "model" replays saved answers from `data/mock_model_answers.json`, so you need no account or API key. The saved answers include planted mistakes (a fake quote, bad output, a timeout) so the controls can be tested. This means the tests prove the **controls** work, not how accurate a real model is. An optional real-model mode exists (`--model real`, needs `ANTHROPIC_API_KEY`) but was not tested.

## Architecture

![Architecture](docs/figure2_architecture.png)

![How a document moves through the tool](docs/how_it_works.png)

| Part | File |
|---|---|
| C1 Ingestion, file checks | `clearmatter/pipeline.py` |
| C3 Matter context | `data/matters.json`, `clearmatter/extractor.py` (`context_package`) |
| C4 Extraction (model) | `clearmatter/extractor.py` |
| C5 Checker (no AI) | `clearmatter/checker.py` |
| C6 Fact store, status gate, C9 audit log, access check | `clearmatter/store.py` |
| C7 Review workbench (commands) | `clearmatter/cli.py` |
| C8 Drafting and chronology | `clearmatter/report.py` |

## Setup

You need Python 3.9 or newer. There is nothing to install.

```
git clone <your repo link>
cd clearmatter-ai
```

Settings (thresholds, users, roles, the fixed "today" date `2026-12-06`) are in `config.json`.

## Run

Fastest way to see everything:

```
python demo.py
```

Or run the commands yourself. Users are `ivy` (intake), `pat` and `sam` (paralegals), `alex` (attorney).

```
python -m clearmatter --user ivy process data/documents
python -m clearmatter --user ivy exceptions
python -m clearmatter --user pat queue
python -m clearmatter --user pat show F-001
python -m clearmatter --user pat validate F-001
python -m clearmatter --user ivy process data/documents_later
python -m clearmatter --user pat correct F-007 "4820.00"
python -m clearmatter --user pat escalate F-020
python -m clearmatter --user pat assign D-008 M-002
python -m clearmatter --user pat report M-001
python -m clearmatter --user pat approve-draft DR-001
```

Other commands: `unassigned`, `reject`, `history`. Put quotes around values that contain `$`. To start over, delete the `state` folder.

## Test

```
python -m unittest -v
```

36 tests cover the checks in the report (T1 to T10). Saved results are in `docs/evidence/`.

## Data

Everything in `data/` is made up. Do not add real client or medical records.

## Known limits

- The model is a stand-in, so accuracy on real documents is not measured.
- Text files only: no PDFs, scans or OCR.
- Three document types, two matters, 15 made-up documents.
- No web page, no database, nothing is sent or emailed.
- The chronology is built from approved facts each time it is printed.
- Not legal advice and not for real client data.

## License

MIT. See `LICENSE`. Contributions: see `CONTRIBUTING.md`. AI use: see `docs/ai_assistance_log.md`.
