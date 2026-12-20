# Contributing

Thanks for helping grow HuggyToons Reel Kit!

## Ground rules

- **Dependency-free:** Python 3.10+ standard library only.
- **English content:** all generated dialogue, captions and prompts stay in
  simple, exact English (the channel's audience is worldwide).
- **Wholesome only:** topics are cute family moments — no scary, sad-ending
  or mean-spirited stories.
- **Backward compatible:** don't break existing CLI flags or JSON fields.

## Adding a topic

Add it to the right list in `TOPIC_CATEGORIES` in `huggytoons_reel_kit.py`
(`father-daughter`, `mother-daughter`, `family`, `seasonal`), or propose a
new category in an issue first.

## Adding a feature

1. Implement it in `huggytoons_reel_kit.py`.
2. Add a test in `tests/test_reel_kit.py`.
3. Update `README.md` and `CHANGELOG.md`.
4. Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

All tests must pass before opening a pull request.
