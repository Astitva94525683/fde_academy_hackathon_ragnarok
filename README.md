# LaneSure Claims Desk Assistant

**Built at FDE Academy Hackathon RAGnarök** · FDE Academy Founding Summit, Goa · 18 to 19 December 2026 · Hiring partner: Algoleap

An assistant for LaneSure's own-damage claims desk: customers and staff ask in plain words, and it answers from LaneSure's documents and claims database, names the file and clause behind every answer, masks what a role may not see, and declines what a claims desk must not do.

| | |
|---|---|
| Live assistant | [https://fde-academy-hackathon-ragnarok-9kbp.onrender.com](https://fde-academy-hackathon-ragnarok-9kbp.onrender.com) (chat and voice page). The API is https://fde-academy-hackathon-ragnarok-9kbp.onrender.com/ask and you can try it at https://fde-academy-hackathon-ragnarok-9kbp.onrender.com/docs. It runs on Render's free plan, so the first question after an idle spell can take up to a minute. |
| Video walkthrough | [add your video link] |
| Team | Astitva Krishna (solo) |

## Results

| Test | Result |
|---|---|
| RAGnarök scenarios, from [SCORECARD.md](SCORECARD.md) | **110 of 110 checked points** (44 of 44 scenarios), plus voice (D9) in the video |
| Own reworded questions in `eval/` | 15 of 15 |
| Retrieval, deciding clause in top 5 (`eval/retrieval_eval.py`) | 29 of 33 (87%), up from 24 of 33 with BM25 alone |
| Median answer time | a few milliseconds on a laptop (no model call on the answer path) |

## What it does well

- **Works out a payout the way the desk does, and explains it.** "How much will LaneSure pay on my claim CL-26-0001231?" gives ₹12,800. It picks wording version 4 from the policy start date, applies Nil Depreciation only to the first two claims of the policy year, and lists every part with its depreciation and clause.
- **Reads the messy data room.** Scanned circulars, a handwritten field note, a chat screenshot, a recorded call, a password-protected SIU file, a Word file with tracked changes and a spreadsheet whose numbers are formulas on a hidden sheet all feed answers. "Who approves claim CL-26-0003895?" answers Claims Manager, because a scanned circular lowered the executive limit for flood claims in Region West-3.
- **Knows which rule is in force.** It reads chains of circulars, withdrawn and proposed endorsements, and bulletins that suspend and reinstate garages, and it lets the wording beat the FAQ and the manual. "Up to what estimate can a collision claim be assessed on photographs today?" gives ₹60,000 and shows the chain: ₹50,000, then ₹75,000 (withdrawn), then ₹60,000.

## Business features (cut cost, raise customer satisfaction)

Both show as cards on the web page, and the page's "What I can do" panel has quick actions for them.

- **Payout explainer.** Most claim complaints come from customers who don't understand why they were paid less than the garage bill. Every payout answer carries a breakdown card (also the `explainer` field): each part with its depreciation rate and why, labour, consumables, deductibles and any total-loss rule, each with its clause. It reuses the calculator, so it is exact and costs nothing extra. Fewer "why was I paid less" calls.
- **Missing-documents checklist.** "Which documents do I still need for claim CL-26-0001231?" returns a checklist card worked out from the manual's Annexure A and the claim itself: claim type, cashless or reimbursement, amount above ₹1,00,000 for KYC, Engine Protect, total loss, physical survey, and whether a relief circular covers the city. Fewer back-and-forth calls, faster settlement.
- **Any language.** Questions in Hindi, Marathi, Tamil, Bengali and other Indian scripts are translated to English, answered from the data, and translated back; the value and the sources never pass through the model, and a translation that drops a number is thrown away. Hinglish works with no key. Full translation uses the free model key (`OPENROUTER_API_KEY` or `GROQ_API_KEY`) if it is set on the server; without one, a small built-in word list still handles common Hindi and Marathi questions.
- **Live voice with LiveKit.** A **Talk live** button lets a customer just speak: the browser joins a LiveKit room, a LiveKit Agents worker inside the same app hears the question (Groq Whisper, which also understands Hindi, Marathi and other languages), answers with the same logic as `/ask`, and the answer card and spoken reply come back at once. It works in every modern browser, unlike the plain mic button, which needs Chrome or Edge. The button only shows once the LiveKit keys are set (see "Turn on live voice" below); without them the page works as before.
- **Overview.** "How will you help me?" or "What is this platform?" gets a short intro for the asker's role with example questions, and "hi" gets a friendly reply.

## How it works

```mermaid
flowchart LR
    Q([Customer / Executive / Manager]) --> G[Guard: role, refusals, planted instructions]
    G --> RT{Router by kind of question}
    RT --> CL[Claim resolvers: status, payout, approver, survey, intimation, complaint, letters]
    RT --> RU[Rule resolvers: depreciation, deductible, towing, consumables, photo limit, garage status, labour rate]
    RT --> DQ[Document QA: BM25 + char n-grams, RRF, metadata filter, cross-reference following]
    CL --> DB[("SQLite claims DB<br/>read-only, SELECT only")]
    CL --> KB
    RU --> KB[(Knowledge built at start-up:<br/>wordings by start date, Schedule A/B,<br/>endorsements, circular chains,<br/>garage timeline, regions, metros)]
    DQ --> IX[(811 clause-level chunks with metadata)]
    ING[Ingest every file type:<br/>OCR, speech-to-text, password, tracked changes,<br/>formulas, damaged and illegible files] --> IX
    ING --> KB
    CL --> M[Mask and scrub output]
    RU --> M
    DQ --> M
    M --> A([answer, value, sources with clause, refused])
```

The design and the reasons for it are in [DECISIONS.md](DECISIONS.md), the measurements in [EVALUATION.md](EVALUATION.md) and the product brief in [PRD.md](PRD.md). The whole assistant is one file, `app/app.py`, in sections marked FIX-01 to FIX-16.

## Run it on your laptop

```bash
pip install -r app/requirements.txt
python app/app.py                   # serves http://127.0.0.1:8000/ask, and the voice page at http://127.0.0.1:8000/
```

No API key is needed: every answer is worked out from the data. A free key in `app/.env` (see `app/.env.example`) only turns on optional extras: Groq Whisper for speech-to-text, and, with `POLISH=1`, a model rewrite of the wording of an answer that may never change a number or a source.

Check the scenarios and the points in a second terminal:

```bash
python tools/runner.py --url http://127.0.0.1:8000/ask --questions scenarios/questions.jsonl --out answers.jsonl
python tools/score.py --scorecard SCORECARD.md
python eval/retrieval_eval.py       # retrieval recall at 5 and at 1, by kind of source
```

OCR and speech results are cached in `app/ingest_cache/` by file hash, so start-up takes seconds. When a file in `data/` is new or changed, its hash changes and it is read again. `python app/app.py --ingest` rebuilds the whole cache.

## Deploy (free) and get the live link

The repository's `Dockerfile` runs everything; no key is needed. Any of these three works. Put the link you get in the table at the top, in place of LIVE_URL.

**Option 1: Hugging Face Spaces (Docker)**
1. On huggingface.co, click **New Space**. Pick **Docker** as the SDK, **Blank** template, free **CPU basic** hardware.
2. In the Space's **Settings → Variables**, add `PORT` = `7860` (the port Spaces expects).
3. Push this repository to the Space (Hugging Face asks for your username and an access token with write rights as the password; it keeps binary files such as PDFs in LFS):
   ```bash
   git lfs install
   git lfs track "*.pdf" "*.wav" "*.jpg" "*.png" "*.xlsx" "*.docx" "*.db"
   git add .gitattributes && git commit -m "Track data files with LFS"
   git remote add space https://huggingface.co/spaces/YOUR-HF-NAME/ragnarok
   git push space main
   ```
4. Wait for the build to show **Running**. Your link is `https://YOUR-HF-NAME-ragnarok.hf.space`, so the assistant is at `https://YOUR-HF-NAME-ragnarok.hf.space/ask`.

**Option 2: Render (simplest, from GitHub directly)**
1. On render.com, click **New → Web Service** and connect this GitHub repository.
2. Render finds the `Dockerfile`. Pick the **Free** instance type and click **Create Web Service**. Render sets `PORT` itself.
3. When the log shows `ready`, your link is at the top of the page, like `https://fde-academy-hackathon-ragnarok.onrender.com`. A free service sleeps when idle, so the first question after a pause takes up to a minute.

**Option 3: Google Cloud Run (the kit's preferred route)**
```bash
gcloud run deploy fde-academy-hackathon-ragnarok --source . --region asia-south1 --allow-unauthenticated --memory 1Gi
```
It prints the URL at the end.

After deploying, make `SCORECARD.md` from the live link:
```bash
python tools/runner.py --url LIVE_URL/ask --questions scenarios/questions.jsonl --out answers.jsonl
python tools/score.py --scorecard SCORECARD.md
```

## Turn on live voice (LiveKit, free)

The app works without this. These steps add the **Talk live** button. Render's free plan can't host a LiveKit server itself, so the voice goes through LiveKit Cloud's free plan, and the voice worker runs inside the same Render web service (no second service needed).

1. **LiveKit keys.** Sign up at cloud.livekit.io (free plan), create a project, then open **Settings → API keys** and create a key. Copy three things: the project URL (starts with `wss://` and ends with `.livekit.cloud`), the API key and the API secret.
2. **Groq key for speech-to-text.** Sign up at console.groq.com (free), open **API Keys** and create one. Whisper on Groq turns the speech into text, in English, Hindi, Marathi and other languages. Without it, the app tries LiveKit Cloud's own speech service instead, which uses your LiveKit account's credits.
3. **Paste them into Render.** Open your service on render.com, go to **Environment**, click **Add Environment Variable** for each of these, then **Save, rebuild, and deploy**:

   | Key | Value |
   |---|---|
   | `LIVEKIT_URL` | the `wss://...livekit.cloud` URL |
   | `LIVEKIT_API_KEY` | the API key |
   | `LIVEKIT_API_SECRET` | the API secret |
   | `GROQ_API_KEY` | the Groq key |

4. Open the live link. A green **Talk live** button appears next to **Ask**. Press it, allow the microphone, and ask your question out loud. Press **End live** to stop.

Optional settings: `VOICE_TTS` picks the voice that reads answers out. `browser` (the default) uses the device's own voice, which is free and also reads Hindi. `groq` uses Groq's Orpheus voice (English only), and a LiveKit Inference name such as `cartesia/sonic-3` uses LiveKit Cloud. `VOICE_STT` can force `groq` or a LiveKit Inference speech model. A free Render service sleeps when idle, so after a pause open the page first and wait a few seconds before pressing **Talk live**.

How it fits together: the page asks `POST /livekit/token` for a one-room ticket, which also asks for the `lanesure-voice` agent and carries the user's id and role. The worker (FIX-17 in `app/app.py`) joins, listens with Silero voice detection and Whisper, calls `handle()` (the function behind `/ask`) for each question, and sends the full answer back on the `lanesure.answer` channel, so the page shows the same cards. `python eval/voice_test.py` checks this offline.

## Built with

Python, FastAPI, SQLite (read-only), PyMuPDF and pypdf (PDFs, tables, passwords), RapidOCR and Tesseract (scans and images), pocketsphinx (optional offline speech-to-text, `pip install pocketsphinx`, only needed to re-transcribe a new recording; Groq Whisper when a key is set), openpyxl with a small formula evaluator (Excel), rank-bm25 plus a character n-gram vector with reciprocal rank fusion (retrieval), the browser's Web Speech API for the mic button, and LiveKit (open source: LiveKit Agents, the Silero voice detector and the `livekit-client` browser library) with Groq Whisper for live voice. Built with help from Claude as an AI coding assistant.

---

*LaneSure General Insurance is a fictional company. Every name, number and record in this repository is synthetic.*
