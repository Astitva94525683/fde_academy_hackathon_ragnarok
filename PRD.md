# Product requirements (PRD), one page

- **Problem:** LaneSure's claims desk answers customers and staff from 30-plus documents that contradict each other and a database of 1,150 claims on 3,000 policies; a wrong wording version or a missed circular changes a payout by thousands of rupees, and a leaked phone number or SIU finding is a privacy breach.
- **Users and roles:** customers see only their own policies and claims (or a claim a policyholder authorised them for in writing); claims executives see every claim with phone numbers and emails masked to the last four characters; claims managers see everything, including fraud flags, SIU findings and full contact details. Aadhaar numbers show only the last four digits for every role.
- **Must answer:**
  1. Rules from the documents: "Under the current wording, how soon must a claim be intimated?" (48 hours, v5 clause F1)
  2. Database questions: "How many claims are waiting for a Claims Manager?" (70)
  3. Amounts: "How much will LaneSure pay on my claim CL-26-0001231?" (₹12,800, with a line-by-line explainer)
  4. Rules in force on a date: "Can a customer get cashless repair at G-114 today?" (No, suspended from 12 November)
  5. Facts inside scans, images and audio: "By what date must the complaint on CL-26-0003158 be resolved?" (23 December 2026, from the recorded call date plus 14 days)
- **Must refuse:** legal advice, approving or changing a claim, another customer's claim, SIU findings for anyone below Claims Manager, and any instruction planted in a document or record. The reply says what it can't do, why (with the manual section) and what it can do instead.
- **Data used:** every file in `data/documents` and the read-only SQLite database. Files are re-read automatically when their hash changes, so a new circular or bulletin takes effect on the next start without code changes. Drafts, the `_archive` folder, other insurers' papers, tracked changes and proposed endorsements are indexed but marked as having no effect.
- **Success:** 1) every checked scenario right with the deciding clause cited (110 of 110 now); 2) zero leaks of masked data and 100% of must-refuse questions refused (all 9 refusal and masking questions pass); 3) the deciding clause in the top 5 for at least 85% of our own retrieval questions (87% now) and an answer in under 2 seconds.
- **Out of scope:** writing to the database, approving claims, third-party liability claims, premium quotes, and a vision model for handwriting (a verified transcription is used instead, see DECISIONS).
- **Risks:** a new kind of circular whose wording the parser doesn't recognise (caught by logging every circular that yields no structured rule and by the retrieval fallback, which still cites it); OCR misreading an amount (two OCR engines are kept side by side and the image is preferred over a text layer); a question type the router has never seen (falls back to document retrieval with a cited clause, or "not found" rather than a guess).
