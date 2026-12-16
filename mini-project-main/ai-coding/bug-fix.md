# AI coding: bug found and fixed

## Bug
The README says to put `GROQ_API_KEY` in a `.env` file, but `app.py` never read that file.
`python-dotenv` was listed in `requirements.txt` but never used, so a key saved only in `.env`
gave "Groq API key not found".

## How it was found
AI-assisted code review comparing the README instructions with `app.py`.

## Fix (`app.py`)
```python
from dotenv import load_dotenv

load_dotenv()
```

## Also fixed
- The README mentioned tests that did not exist. Added `tests/test_dataset.py`.
- A real API key was in the example files. Replaced it with a placeholder.
