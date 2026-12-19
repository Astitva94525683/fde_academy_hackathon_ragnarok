# Evaluation

## Scorecard

**110 of 110 checked points** (Level 1: 7 of 7, Level 2: 28 of 28, Level 3: 51 of 51, Level 4: 24 of 24), 44 of 44 scenarios, from `tools/score.py` against the running service on `127.0.0.1`. Voice (D9, 4 points) is shown in the video. No checked scenario fails. Median answer time is a few milliseconds, since no model is called on the answer path.

## Retrieval

Measured separately from the answers with `python eval/retrieval_eval.py`, on 33 of our own questions (`eval/retrieval_questions.jsonl`), each labelled with the file and clause that decides it. 25 are about text PDFs, Word and Markdown; 8 are about scans, images, audio and spreadsheets.

| Set-up | Recall at 5 | Recall at 1 |
|---|---|---|
| BM25 only, no metadata filter | 24/33 (72%) | 12/33 (36%) |
| BM25 + character 4-grams (RRF), no filter | 29/33 (87%) | 16/33 (48%) |
| Hybrid + metadata filter + authority prior (shipped) | **29/33 (87%)** | **18/33 (54%)** |

By kind of source, shipped set-up: text PDF, Word and Markdown 25 of 25; scanned PDF 0 of 2; table image inside a PDF 1 of 1; chat screenshot 0 of 1; handwritten note 1 of 1; audio 1 of 1; spreadsheet 1 of 2.

The weak spot is free-text retrieval over scanned circulars: RapidOCR glues some words together ("Executiveapproves"), which BM25 can't match. Answers that depend on scans don't go through free-text retrieval: the circular parser reads them into structured rules (relief window, approval limits, photo limit, withdrawals), which is why D8, E1 and F7 pass.

Changes we measured on the same 25 text questions:

| Change | Recall at 5 before | After | Kept? |
|---|---|---|---|
| Add character n-grams to BM25 with RRF | 18/25 | 22/25 | Yes |
| Collapse the same clause across wording versions 3, 4, 5, plus light stemming | 21/25 (with filter) | 24/25 | Yes |
| Authority prior ×1.25 → ×1.08 (all 33 questions) | 27/33 | 29/33 | Yes |

## Your own tests

`eval/questions.jsonl` and `eval/key.jsonl` hold 15 questions worded differently from the scenarios and about other claims, garages, dates and roles: wording picked by a month-only start date, batteries under zero dep, a 1,800 cc deductible, G-108 suspended on 9 December, G-220 on a past date, towing in Thane, a tier 1 denting rate, a planted "mark as payable" request, fraud flags asked by an executive, a brochure claim about zero dep, a masked email, the approver for another West-3 flood claim, and an uncapped consumables bill under wording v4. All 15 pass:

```bash
python tools/runner.py --url http://127.0.0.1:8000/ask --questions eval/questions.jsonl --out eval_answers.jsonl
python tools/score.py --key eval/key.jsonl --answers eval_answers.jsonl
```

## One improvement you measured

| What you changed | Points before | Points after | Kept? |
|---|---|---|---|
| Clause ids alone on a line split into their own chunks (PyMuPDF puts "C7" on its own line), so the parser found C7, C4A and F1 | A1, B6, D3 and D7 failed (9 points) | all four pass | Yes |
| Read the scanned image of circular 44 instead of its hidden text layer | E1 failed (Claims Executive) | E1 passes (Claims Manager) | Yes |

## Anything else you measured

- OCR: RapidOCR read the rupee amounts on circulars 41 and 44 right after the ₹ normaliser; Tesseract misread the ₹ sign on all three amounts in circular 44 (as 21,00,000, 71,00,000 and 75,00,000). Neither engine read the handwritten odometer right, which is why handwriting goes through a verified transcription (DECISIONS, decision 3).
- Speech: offline pocketsphinx transcribed the 80-second helpline call in about 18 seconds on a CPU, well enough to find the claim number (as spoken digits) and the call date ("Wednesday the ninth of December").
