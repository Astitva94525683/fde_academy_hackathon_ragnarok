# Our own tests

- `questions.jsonl` and `key.jsonl`: 15 reworded questions in the scorer's format, checked with `tools/score.py --key eval/key.jsonl`.
- `retrieval_questions.jsonl` and `retrieval_eval.py`: 33 questions labelled with their deciding file and clause; `python eval/retrieval_eval.py` prints recall at 5 and at 1 for three retrieval set-ups, by kind of source.

The commands are in `EVALUATION.md`.
