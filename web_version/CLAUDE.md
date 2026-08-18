# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The web version of the digit-recognition app: a Flask backend serving a browser `<canvas>` page where the user draws a digit (0-9) with the mouse/touch, which is POSTed as a PNG to `/predict` and classified by a scikit-learn model. See `../desktop_version/` for the Tkinter-based desktop equivalent; the two versions are independent codebases (each has its own `train_model.py` and `digit_model.pkl`) and don't share files.

## Commands

Install dependencies:
```
pip install -r requirements.txt
```

Retrain the model (regenerates `digit_model.pkl` from scratch, no internet required — uses `sklearn.datasets.load_digits`, not MNIST):
```
python train_model.py
```

Run the dev server:
```
python app.py
```
Then open `http://127.0.0.1:5000/`. `app.run(debug=True)` in `app.py` enables the Flask reloader/debugger — fine for local dev, not meant for production deployment as-is.

Double-clicking `실행.bat` in Explorer does the same thing non-interactively: installs `requirements.txt` if `flask` isn't importable yet, starts `app.py`, and opens the default browser to the app after a short delay.

There is no lint config or test suite in this folder.

## Architecture

- `app.py` — Flask app with two routes: `/` renders `templates/index.html`; `/predict` accepts a JSON body `{"image": "data:image/png;base64,..."}`, decodes it, and returns `{"prediction": int, "confidence": float}`. On import, `ensure_model()` loads `digit_model.pkl` if present, otherwise calls into `train_model.py` to create it on the fly — so the very first request after a fresh clone will be slow (training happens inline, synchronously, blocking that request).
- `train_model.py` — trains an `MLPClassifier` on sklearn's built-in 8x8 `load_digits` dataset and pickles it to `digit_model.pkl` via `joblib`. Identical training code to `../desktop_version/train_model.py` by design (same model format), but intentionally not shared/imported across folders — keep both in sync manually if you change the training approach.
- `templates/index.html` — the entire frontend (HTML/CSS/JS inline, no build step, no frontend framework). Draws to a `<canvas>`, tracks strokes with `mousedown`/`mousemove`/`touchstart`/`touchmove` handlers, and on "인식하기" calls `canvas.toDataURL("image/png")` and `fetch("/predict")`.
- `실행.bat` — Explorer-double-click launcher for non-technical use.

### The drawing → prediction pipeline (the one thing worth understanding across files)

The canvas is 280x280px, but the model is trained on 8x8 grayscale images (sklearn's native digit format), so `app.py`'s `/predict` handler does the format conversion:
1. Client-side, the canvas is filled white on load/clear, and strokes are drawn in black (`ctx.strokeStyle = "black"`) — this must stay a black-on-white PNG for the server-side conversion below to be correct.
2. Server-side, the base64 PNG is decoded, converted to grayscale (`convert("L")`), and downsampled to 8x8 with `Image.LANCZOS`.
3. Pixel values are inverted and rescaled: the PNG is black-strokes-on-white (0=black stroke, 255=white bg), but `load_digits` format is the opposite convention (bright stroke ~16, dark background ~0). This inversion+rescale step is the most likely place to break behavior if either the frontend's stroke/background colors or the model's training data change.

Because training data is sklearn's built-in 8x8 digit set rather than MNIST, real-world mouse-drawn accuracy is noticeably lower than the ~97% test-set accuracy `train_model.py` reports — this is a known/expected limitation of the current approach, not a bug.

## Notes for future changes

- `model` is loaded once at import time as a module-level global in `app.py`, not per-request — if you add a "retrain" endpoint or hot-reload the model file, you'll need to reload this global explicitly.
- There's no CORS handling, auth, or rate limiting — this is a local single-user dev app, not hardened for public deployment.
