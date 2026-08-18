# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The desktop version of the digit-recognition app: a Tkinter GUI where the user draws a digit (0-9) with the mouse and a scikit-learn model predicts it. No web server, no build step — it's launched by double-clicking a file in Windows Explorer. See `../web_version/` for the Flask-based browser equivalent; the two versions are independent codebases (each has its own `train_model.py` and `digit_model.pkl`) and don't share files.

## Commands

Retrain the model (regenerates `digit_model.pkl` from scratch, no internet required — uses `sklearn.datasets.load_digits`, not MNIST):
```
python train_model.py
```

Run the app from a terminal (shows tracebacks in-console, useful for debugging — the `.pyw`/`.bat` entry points swallow the console window):
```
python digit_recognizer.pyw
```

There is no lint config, test suite, or package manifest (`requirements.txt`) in this folder. Dependencies (`numpy`, `scikit-learn`, `pillow`, `joblib`) are installed directly into the system/user Python environment, not a venv.

## Architecture

- `digit_recognizer.pyw` — the entire app: Tkinter UI, mouse-drawing handlers, and inference, in one file (`DigitRecognizerApp` class). On startup, `ensure_model()` loads `digit_model.pkl` if present, otherwise calls into `train_model.py` to create it on the fly.
- `train_model.py` — trains an `MLPClassifier` on sklearn's built-in 8x8 `load_digits` dataset and pickles it to `digit_model.pkl` via `joblib`. Exposes `train_and_save()`, imported directly by `digit_recognizer.pyw` when no model file exists yet.
- `digit_model.pkl` — the trained model artifact. Checked into the repo directory (not `.gitignore`d) so the app doesn't need to retrain on first launch.
- `실행.bat` — Explorer-double-click launcher. Prefers `pythonw` (no console window) and falls back to `python`; shows a Korean error message and pauses if neither is on PATH.

### The drawing → prediction pipeline (the one thing worth understanding across files)

The canvas is 280x280px, but the model is trained on 8x8 grayscale images (sklearn's native digit format), so `DigitRecognizerApp.recognize()` does the format conversion:
1. Every mouse-drag event draws onto *both* the visible Tkinter `Canvas` and an in-memory `PIL.Image` (`self.pil_image`) of the same size — the canvas is only for display, the PIL image is what actually gets fed to the model.
2. On "인식하기" (Recognize), the PIL image is downsampled to 8x8 with `Image.LANCZOS`.
3. Pixel values are inverted and rescaled: canvas is black-strokes-on-white (0=black stroke, 255=white bg), but `load_digits` format is the opposite convention (bright stroke ~16, dark background ~0). This inversion+rescale step is the most likely place to break UI-to-model behavior if either side changes.

The web version (`../web_version/app.py`) implements the exact same inversion/rescale logic server-side against a PNG uploaded from a browser `<canvas>` — keep the two in sync if you change the convention on either side.

Because training data is sklearn's built-in 8x8 digit set rather than MNIST, real-world mouse-drawn accuracy is noticeably lower than the ~97% test-set accuracy `train_model.py` reports — this is a known/expected limitation of the current approach, not a bug.

## Environment note

This project has no `git` remote and is developed locally on Windows; entry points assume a Windows Python install (`pyw.exe`/`pythonw.exe` launcher, Windows `py` launcher registered for `.pyw`). Non-Windows compatibility was never a design goal.
