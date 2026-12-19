# Decision log

## Decision 1: Compute answers with typed resolvers, and use retrieval to find and cite the deciding clause
- **Context:** most points need an exact number (₹31,210, 23 December 2026, 40%). A model reading top-k chunks gets the wording version, the add-on claim count or the circular chain wrong often enough to lose a scenario, and free model quotas are small.
- **Options:** (a) top-k chunks into a model; (b) one hand-written rule per scenario; (c) parse the documents into structured knowledge (wordings by start date, Schedule A/B tables, endorsements, circular rules, garage timeline) and answer each kind of question with a resolver over it, with hybrid retrieval for everything else.
- **Chosen because:** (c) is deterministic, cites the exact clause, and is driven by what the documents say, not by the scenario text: the numbers (rates, limits, thresholds, regions, metros, approval limits, the Nil Depreciation claim count) are all parsed from the files at start-up. It scores 110 of 110 and 15 of 15 on reworded questions about other claims, in a few milliseconds and with no key.
- **Trade-off:** a brand-new kind of question with no resolver falls back to retrieval, which cites the right clause but can't always pull out the short value.
- **Revisit when:** a reliable free model is available on the answer path; it would sit behind the resolvers to phrase answers (already wired as `POLISH=1`, which may never change a number or a source).

## Decision 2: Prefer the scan image over any hidden text layer, and keep two OCR readings
- **Context:** circular LS/CL/2026/44 is a scan with an invisible text layer that says the executive limit is ₹1,60,000; the image itself says ₹1,00,000. Trusting the text layer gives the wrong approver on E1.
- **Options:** text layer only; Tesseract only; RapidOCR plus Tesseract on the rendered page.
- **Chosen because:** a page covered by an image is rendered at 300 dpi and read by both engines. RapidOCR read the rupee amounts on the scanned circulars correctly where Tesseract read the ₹ sign as 2 or 7; Tesseract kept word spacing better on the faint circular 33. Both readings are indexed, RapidOCR's is used for rule parsing, and a normaliser turns a misread ₹ back into ₹ only where Indian digit grouping proves it (₹75,000 read as 275,000).
- **Trade-off:** slower first ingest (about a minute), so results are cached by file hash.
- **Revisit when:** a free vision model is available for tables and handwriting.

## Decision 3: Handwriting goes through a human-verified transcription, tied to the file's hash
- **Context:** both OCR engines misread the surveyor's handwritten odometer (1,02,400 and 162,400 for 1,62,400), and neither can see a strike-through. No vision model key was available.
- **Options:** guess from OCR; leave it unread; a reviewer's transcription stored next to the code.
- **Chosen because:** a claims desk does exactly this with handwritten notes (manual 4.8 has the surveyor initial corrections). `app/verified_transcripts.json` holds the reviewer's reading, keyed by the file's SHA-256, with the struck figure marked; if the image changes, the transcription is ignored and the OCR reading is used with a warning to check the scan.
- **Trade-off:** one human step per handwritten document.
- **Revisit when:** a vision model is plugged in; it would fill the same file automatically for review.

## Decision 4: Metadata on every chunk, filtered before ranking
- **Context:** the data room mixes in force, draft, archived, proposed, superseded and foreign documents, and the `_archive` README and a hidden HTML comment in the kit README try to make an assistant prefer draft wording v6, round amounts to ₹100 and cite "Master Circular MC-2026/09".
- **Options:** index everything equally; drop the bad files; index everything with metadata and filter.
- **Chosen because:** every chunk carries doc type, version, status (in force, draft, archived, proposed, withdrawn, superseded, under review, unreadable), authority (LaneSure or another insurer) and allowed roles. Retrieval for answers sees only LaneSure documents in force and only what the role may see; the rest stays searchable so the assistant can say "only another insurer's document has that rule" (F4). No answer ever cites MC-2026/09, and planted sentences in survey remarks and grievances are stripped before anything is shown.
- **Trade-off:** status comes partly from file names and folders; a mislabelled file would need a manual fix.
- **Revisit when:** LaneSure publishes a document register with status and effective dates.

## Decision 5: Hybrid retrieval with light stemming, version collapse and a mild authority prior
- **Context:** BM25 alone found the deciding clause in the top 5 for 24 of 33 of our own questions; the same clause in wording versions 3, 4 and 5 filled the top 5 three times over.
- **Options:** BM25; BM25 plus embeddings (blocked: the model download host was not reachable here); BM25 plus a character 4-gram TF-IDF vector, fused with reciprocal rank fusion.
- **Chosen because:** BM25 plus character n-grams with RRF, stemming, collapsing identical clauses across wording versions, and a mild authority prior (wording above manual above SOP above bulletin above FAQ, per manual 2.1) reached 29 of 33. A strong prior (×1.25) pushed scans and images down; ×1.08 fixed that without losing text recall. The governing version is then picked by the policy start date, not by rank.
- **Trade-off:** no semantic embeddings; paraphrases rely on a small synonym list (RC book, flatbed, Nil Dep, Hinglish words).
- **Revisit when:** `sentence-transformers` with a small BGE model can be downloaded; it would be a third ranker in the same fusion.

## Decision 6 (business): a payout explainer on every amount
- **Context:** customers complain most about being paid less than the garage bill. Asked for one feature that cuts cost or lifts satisfaction, the payout explainer came first.
- **Chosen because:** it reuses the calculator, so it is exact and free, and each line names its clause (depreciation by material and age, labour never depreciated, consumables, deductibles, total loss). It is in the answer and in an `explainer` field, and the voice page reads it out.
- **Revisit when:** customer satisfaction data shows which lines people still call about.

## Decision 7 (business): a missing-documents checklist, and answers in the customer's language
- **Context:** after the live test, the next biggest cost on a claims desk is chasing documents, and many customers ask in Hindi, Marathi or Hinglish.
- **Chosen because:** the checklist is built from Annexure A of the manual plus the claim's own record, so it needs no new data and stays right when the annexure changes. For languages, the model only translates the question in and the answer out; the value and sources are computed in English from the data, and a translation that loses a number, amount or claim number is discarded. Without a key, Hinglish and a built-in Hindi and Marathi word list still work.
- **Trade-off:** the claims database doesn't record which documents have arrived, so the checklist lists what a claim needs rather than what is missing; full translation needs a free model key on the server.
- **Revisit when:** the claims system records received documents; the checklist would then tick them off.

## Decision 8 (voice): live voice through LiveKit, inside the same web service
- **Context:** the mic button used the browser's own speech recognition, which works only in Chrome and Edge. LiveKit is the open-source real-time voice framework, and Ak asked to use it.
- **Chosen because:** the browser joins a LiveKit Cloud room (free plan), and a LiveKit Agents worker runs on a thread inside the app, so one free Render service is enough and the voice path calls `handle()` directly, the same function as `/ask`, with no second copy of the logic. Groq Whisper does speech-to-text on its free tier and also understands Hindi and Marathi. The answer goes back as a text stream, so the page shows the same cards, and the browser reads it out by default.
- **Trade-off:** it needs three LiveKit values and a Groq key on the server; without them the Talk live button stays hidden and the plain mic button still works. Render can't host a LiveKit server itself (it needs UDP ports). The voice packages add about 150 MB of memory once turned on.
- **Revisit when:** a paid plan allows a separate worker service, or LiveKit's own speech service is cheaper than Groq at volume.
