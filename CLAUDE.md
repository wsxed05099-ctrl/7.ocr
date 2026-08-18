# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A handwritten-digit-recognition project (draw 0-9, a scikit-learn model predicts it), implemented twice as independent, non-shared codebases:

- `desktop_version/` — Tkinter GUI, double-click-to-run on Windows. See `desktop_version/CLAUDE.md`.
- `web_version/` — Flask backend + browser `<canvas>` frontend. See `web_version/CLAUDE.md`.

Both use the same training approach (`MLPClassifier` on sklearn's built-in 8x8 `load_digits` dataset — no MNIST, no internet required) and the same canvas-to-model pixel conversion (downsample to 8x8, invert black-on-white strokes to sklearn's bright-on-dark convention). Each folder has its own `train_model.py` and `digit_model.pkl` — they are duplicated on purpose, not imported across folders, so the two versions can diverge independently. If you change the training or pixel-conversion approach in one, check whether the other needs the same change.

There is no repo-wide build/lint/test command — each subfolder is a self-contained Python project with its own dependencies and entry points; see each subfolder's `CLAUDE.md` for specifics.
