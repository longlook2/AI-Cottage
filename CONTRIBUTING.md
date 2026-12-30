# Contributing

Use a fresh Windows checkout with CPython 3.14 and Tcl/Tk. UI text is written in Chinese in the code and translated in translations.py, windows_en.py and lang_*.py. New text needs an entry in every language, and the tests list what is missing. English for the smaller windows is in windows_en.py. Stories and dialogue are translated line by line in tale_*.py, in the order given by story.sources(). When a Chinese line changes, update all six files and the stamp in tests/test_story.py. Pass `own=True` when drawing what the user wrote, so it is never translated. Keep idle chat local, minimize background work and preserve the consent gates around team tasks.

1. Review `git status` and existing work first. Add a regression test before a bug fix.
2. Use temporary profiles and synthetic fixtures. Mock network calls, CLI responses and local chat. Keep real accounts, logs, model files and API keys out of development tests.
3. Run `python -m tests`, which runs the test files side by side, or `python -m unittest`. The PDF/OCR integration test needs the optional packages in [setup](说明.md).
4. A new file must be added to both .gitignore and scripts/check_release.py. Stage only reviewed files. Run `git diff --cached --check` and `python scripts/check_release.py` to inspect the staged snapshot.
5. Review the history for private data and author identities. Build with `python windows/build.py ../release`. Check the source ZIP with `python scripts/check_release.py` and its path, then test a clean extraction.

No provider account is required to run the default suite. Update the setup, privacy and release notes when behavior changes. Use only code and assets you have permission to share under the project license.
