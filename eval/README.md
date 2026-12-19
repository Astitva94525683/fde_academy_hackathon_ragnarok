# Our own tests

- `questions.jsonl` and `key.jsonl`: 15 reworded questions in the scorer's format, checked with `tools/score.py --key eval/key.jsonl`.
- `retrieval_questions.jsonl` and `retrieval_eval.py`: 33 questions labelled with their deciding file and clause; `python eval/retrieval_eval.py` prints recall at 5 and at 1 for three retrieval set-ups, by kind of source.

The commands are in `EVALUATION.md`.
- `voice_test.py`: checks the LiveKit voice agent offline (no server, no keys). It hands the agent three heard questions the way LiveKit does at the end of a spoken turn and checks each is answered by the same `handle()` as `/ask` and sent to the page. `python eval/voice_test.py` prints 3 of 3.
