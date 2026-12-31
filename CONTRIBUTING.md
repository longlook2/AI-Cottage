# Contributing

Use a fresh Windows checkout with CPython 3.14 and Tcl/Tk. Run commands from the checkout root. Use package imports such as `from src.core import cottage`. UI text is written in Chinese in the code and translated in translations.py, windows_en.py and lang_*.py. New text needs an entry in every language, and the tests list what is missing. English for the smaller windows is in windows_en.py. Stories and dialogue are translated line by line in tale_*.py, in the order given by story.sources(). When a Chinese line changes, update all six files and the stamp in tests/test_story.py. Pass `own=True` when drawing what the user wrote, so it is never translated. Keep idle chat local, minimize background work and preserve the consent gates around team tasks.

1. Review `git status` and existing work first. Add a regression test before a bug fix.
2. Use temporary profiles and synthetic fixtures. Mock network calls, CLI responses and local chat. Keep real accounts, logs, model files and API keys out of development tests.
3. Run `python -m tests`, which runs the test files side by side, or `python -m unittest`. The PDF/OCR integration test needs the optional packages in [setup](docs/说明.md).
4. A new file must be added to both .gitignore and scripts/check_release.py. Stage only reviewed files. Run `git diff --cached --check` and `python scripts/check_release.py` to inspect the staged snapshot.
5. Review the history for private data and author identities. Build with `python windows/build.py ../release`. Check the source ZIP with `python scripts/check_release.py` and its path, then test a clean extraction.

No provider account is required to run the default suite. Update the setup, privacy and release notes when behavior changes. Use only code and assets you have permission to share under the project license.

## Source map

| Folder | Responsibilities |
| --- | --- |
| [core](src/core) | Startup, profiles, backups, local models and activity registration |
| [ui](src/ui) | Windows, menus, onboarding and the guided tour |
| [residents](src/residents) | Characters, movement, relationships and conversations |
| [team](src/team) | Task planning, consent, sources, reviews and reports |
| [life](src/life) | Calendar, stories, memories and room decoration |
| [activities](src/activities) | Reading, study tools, notes, crafts and movie night |
| [usage](src/usage) | Local activity, quotas and the approval helper |
| [i18n](src/i18n) | Interface text and multilingual dialogue |
| [art](src/art) | Pixel art, room and skyline rendering |

Keep launchers at the repository root. Add each reviewed source file to both .gitignore and scripts/check_release.py. Windows builds preserve the package paths. See the [Windows guide](windows/README.md) for install and build instructions.
