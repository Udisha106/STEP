# PeerPath

A learning helper for blind and low-vision learners: a textbook page or question goes in,
a simple, spoken explanation grounded in the chapter comes out.

## Folders and owners
| Folder | What it holds | Owner |
|---|---|---|
| backend/ | Python server | Person A |
| web/ | App screen and accessibility | Person B |
| data/chapters/ | Textbook chapter (not uploaded to GitHub) | Person A |
| docs/ | API contract and notes | Both |

## Setup (Python 3.10 or newer)
Windows (PowerShell), from the peerpath folder:

    py -m venv .venv
    .venv\Scripts\python -m pip install -r backend/requirements.txt
    copy .env.example .env
    notepad .env
    cd backend
    ..\.venv\Scripts\python check_key.py
    ..\.venv\Scripts\python -m uvicorn app.main:app --reload

Mac or Linux:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r backend/requirements.txt
    cp .env.example .env    # then open .env and paste your key
    cd backend
    ../.venv/bin/python check_key.py
    ../.venv/bin/python -m uvicorn app.main:app --reload

Then open http://localhost:8000. To run the tests: `python -m pytest` from backend/, using the same .venv Python.

## Textbook
From backend/, run `python download_book.py` once (NCERT Class 7 Science). The PDFs are not uploaded to GitHub.

## Environment variables (.env)
- GEMINI_API_KEY: free key from https://aistudio.google.com
- GEMINI_MODEL: which model to use

## Git for two people
- `main` always works. Never commit to it directly.
- One branch per task: `a/explain-api`, `b/camera-button`.
- Small pull requests; the other person reviews and merges.
- Run `git pull` on main before starting a new branch.

## Limits to remember
- The free tier has request limits, and Google may use what you send to improve its products.
  Do not send learners' names, faces or other personal details.
- Hindi output needs a human check. Tamil and Telugu are unchecked until a speaker reviews them.
