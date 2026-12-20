# Changelog

## v0.2.0 — 2026-12-20

- Topic library grown from 10 to 25 topics in four categories:
  `father-daughter`, `mother-daughter`, `family`, `seasonal`
  (use `--category` with `--random`, `--list-topics` or `--calendar`).
- `--prompts`: copyable image + video prompt for every scene. Image prompts
  start with an identical character lock so faces stay consistent across
  scenes; video prompts carry the exact dialogue and ban subtitles.
- `--calendar`: weekly content calendar, 7 days x 2 upload slots
  (default 20:00 and 23:30) with topic, category and rotating mood.
  Supports `--days`, `--slots`, `--start`, `--seed`, `--category`.
- `--output` / `-o`: save any output (plan, prompts, calendar, topic list)
  to a file instead of printing it.
- `--version` flag. Plans now include `mood` and `category` fields.
- `examples/` folder with a generated plan (with prompts) and a weekly
  calendar. `CONTRIBUTING.md` added.
- Test suite grown from 6 to 11 tests. Fully backward compatible with v0.1.0.

## v0.1.0 — 2026-12-20

- First release: turn a wholesome family story idea into a reel plan with a
  hook, four timed scenes with exact English dialogue, caption, five
  hashtags, pinned comment and cover text.
- `--topic`, `--random` (with `--seed`), `--list-topics`, `--duration`,
  `--mood` (cute/funny/emotional), `--format markdown|json`.
- Dependency-free Python 3.10+, MIT licensed, 6 unit tests.
