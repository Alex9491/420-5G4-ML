# AGENTS.md

This directory (`agent/`) is the C++ part of the Atelier ML repo. The other
parts live alongside it, plus the GUI app here:
- `../apprentissage/` — Python/sklearn notebooks (Pokemon win-rate regression).
- `../analyse_image/` — Python/Keras notebooks (Fashion-MNIST CNN).
- `gui/` (here) — CustomTkinter library GUI built from `maquettes/`, using `bibliotheque_py`.
- `maquettes/` (here) — UI wireframes for the GUI.
- `chatsLogs/` (here) — session recaps, one Markdown file per session.
- `agent/` (here) — C++17 library-management CLI + CMake (main deliverable).

No test suite, linter, formatter, or CI exists. Verify changes by building
cleanly and running the affected app/notebook.

## C++ app

CMake builds `bibliotheque_core` from the explicit core sources
(`book.cpp`, `user.cpp`, `library.cpp`, `filemanager.cpp`), then links
`main.cpp` into the CLI and `bindings.cpp` into the Python module. Add new core
sources to `bibliotheque_core`.
```
mkdir -p build && cd build
cmake ..
make
```
Run with a data directory (it appends `books.txt` / `users.txt`):
```
# from agent/
./build/bibliotheque -d data
# from agent/build/
./bibliotheque -d ../data
```
- `-d/--data-dir` is required for persistence. Without it the filenames are
  empty, so nothing is loaded or saved.
- Menu action 12 saves; quitting with `0` saves automatically. Other edits stay
  in memory until then.
- `Library` owns `Book`/`User` via `unique_ptr`; `FileManager` handles files.
- Book lines are `title|author|isbn|1or0|borrowerId`; user lines are
  `name|userId|isbn1,isbn2`. `|` cannot appear in fields.
- User-facing strings and comments are French; keep them French.
- `data/*.txt` are tracked fixtures: running the app and saving mutates them.

## Python notebooks (siblings of this directory)

Install dependencies from the repo root (`..`): `pip install -r ../requirements.txt`

- Launch Jupyter with the working directory set to the notebook's folder.
  All paths are relative (`datas/...`, `modele/...`):
  `cd ../apprentissage && jupyter lab` or `cd ../analyse_image && jupyter lab`.
- `../analyse_image/datas/` is gitignored and absent on a fresh clone; those
  notebooks need the Fashion-MNIST files there first. `../apprentissage/datas/`
  is tracked.
- Running notebooks overwrites tracked artifacts:
  `../apprentissage/datas/dataset.csv`,
  `../apprentissage/modele/modele_pokemon.mod`,
  `../analyse_image/modele/modele.json`,
  and `../analyse_image/modele/modele.weights.h5`. Check diffs before committing.
- The repo-root `.venv/` is not portable (built at `/home/alex/...` for Python
  3.12; `/usr/bin/python3` is 3.13 here and `.venv/bin/pip` fails). Do not rely
  on it; create a fresh venv with a compatible interpreter.

## GUI app (`gui/`)

CustomTkinter library interface, built from the wireframes in `maquettes/`.
- Uses its own venv: `gui/.venv` (gitignored). Do not use the repo-root `.venv`,
  which is stale/non-portable.
- Build `bibliotheque_py` first (see Python bindings); `app.py` adds `../build`
  to `sys.path`, so no `PYTHONPATH` is needed.
- Setup: `cd gui && /usr/bin/python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt`
- Run: `cd gui && .venv/bin/python app.py` (requires X11 / `DISPLAY`).
- Current scope: book and user management are functional — books support
  add/delete, search by title/author, all/available lists, borrow/return; users
  support add and list with borrowed counts/ISBNs. Data is loaded from `../data`
  at startup; changes stay in memory until saved.
- Search uses `Filtre : Titre` / `Filtre : Auteur`; press Enter to run the
  active search. Filter icon: `gui/icon/filter.png`.
- Borrowing asks for a user ID. Borrowed books show `Retourner` instead of
  `Emprunter`; deleting a borrowed book is blocked.
- Users: `Afficher tous les utilisateurs` calls `get_all_users()` and refreshes
  when the tab opens; the add form calls `add_user(name, user_id)` and rejects
  empty or duplicate IDs.
- `Paramètres` shows a `statistics()` summary refreshed when the tab opens or
  via `Statistiques`. `Sauvegarder` calls `save_data()`; `Créer une sauvegarde`
  calls `save_data()`, replaces `*.txt.backup`, then calls `create_backup()`.
- Keep `customtkinter` out of the root `requirements.txt`.

## Python bindings (`bindings.cpp`)

- Module `bibliotheque_py` exposes `Book`, `User`, and a `Library` facade with
  the 13 `displayMenu` actions.
- `main.cpp` is never part of the module; the module links `bibliotheque_core`.
- Build with system Python 3.13 (same minor as the GUI venv):
  `cmake -S . -B build -DPython_EXECUTABLE=/usr/bin/python3 && cmake --build build -j`
- Import from `agent/`:
  `PYTHONPATH=build /usr/bin/python3 -c "import bibliotheque_py"`.
- Use a temp copy of `data/` for tests: `save_data()` and `create_backup()`
  write files.

## Session logs (`chatsLogs/`)

Keep one Markdown recap per session in `chatsLogs/` (e.g.
`2026-11-29_session.md`). Summarize requests, changes, commits, decisions, and
verification concisely; do not dump raw transcripts or secrets.

## Conventions

- Commit messages are French and prefixed `[FEAT]`, `[TACHE]`, `[REMISE]`,
  `[SAUVEGARDE]`, `[DOCS]`, or `[TEST]`.
- `build/` and the repo-root `.venv/` are gitignored.
- `chatsLogs/` is intentionally tracked (session summaries).
