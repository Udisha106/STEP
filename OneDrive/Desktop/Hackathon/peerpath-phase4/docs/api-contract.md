# API contract (version 1)

Both people build against this. Change it only through a pull request that both approve.
Languages: `en`, `hi`, `ta`, `te`. Only `en` and `hi` can be checked by the team for now.

## GET /api/health  (built)
`{"status": "ok", "key_set": true, "model": "gemini-3.5-flash-lite"}`

## POST /api/explain  (Phase 2)
Form data: `language` (required), `level` ("normal" or "simpler"), and one of `text` or `image`.
```json
{
  "covered": true,
  "answer": "Leaves make food by photosynthesis.",
  "source_lines": ["exact line copied from the chapter"],
  "terms_missing": [],
  "audio_url": null
}
```
If the chapter does not cover the question: `covered` is false, `source_lines` is empty, and `answer` says so.
If `audio_url` is null, the app reads `answer` with the browser's own voice.

## Errors (all endpoints)
`{"detail": "A short sentence that can be read aloud"}` with status 400 (bad input), 429 (free limit reached) or 502 (AI service failed).

## POST /api/tutor/start
JSON: `{"learner": "s01", "topic": "photosynthesis", "known": "...", "language": "en"}`
Returns `covered`, `session_id`, `explanation`, `source_lines`, `quiz` (3 questions, 3 options each, no answers).

## POST /api/tutor/quiz
JSON: `{"session_id": 1, "answers": [0, 2, 1]}`. Returns `score`, `total`, `results`.

## GET /api/report?days=7
Returns concepts learners got wrong, most learners first.
