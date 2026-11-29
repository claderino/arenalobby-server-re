# ArenaLobby server reconstruction

C++17 reconstruction of the NCSoft Blade&Soul **ArenaLobby** daemon
(`ArenaLobby.exe`, service version `0.0.210.496`).

* `SUMMARY.md` — what it is, RE method, layout, build/run, scope and safety.
* `analysis/verification.md` — differential test results.
* `analysis/BINARY_REPORT.md`, `FRAMEWORK_SURVEY.md` — RE evidence.
* `ArenaLobby/` — source, configs, data and `build.bat`.
* `release/` — finished EXE plus byte-identical production configs/data and
  ABI-compatible companion DLLs.

Build: `ArenaLobby\build.bat`. Rebuild the release folder:
`python tests\make_release.py`.

Never run the release folder against production ports while the real daemon is
running. Use a private copy with rewritten ports (see `tests/our_run` setup in
`tests/make_our_run.py`). `D:\service` was treated as read-only throughout.
