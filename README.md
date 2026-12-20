# HuggyToons Reel Kit

A tiny, dependency-free Python tool that turns a wholesome family story
idea into a ready-to-produce short-form reel plan.

It was built for [@huggytoons](https://www.instagram.com/huggytoons/),
a channel of cute father-daughter animated reels, but anyone making
wholesome family shorts can use it.

## What it generates

- A scroll-stopping hook
- Four timed scenes with visuals and exact English dialogue
- A caption and five hashtags
- A pinned comment and cover text

## Requirements

Python 3.10 or newer. No third-party packages.

## Usage

Generate a plan from your own idea:

```bash
python3 huggytoons_reel_kit.py --topic "She saved her last cookie for Daddy"
```

Pick a built-in topic (use `--seed` for a reproducible pick):

```bash
python3 huggytoons_reel_kit.py --random --seed 7
python3 huggytoons_reel_kit.py --list-topics
```

Change the length and mood, or get machine-readable output:

```bash
python3 huggytoons_reel_kit.py --topic "Her drawing melted Daddy's heart" \
    --duration 24 --mood emotional --format json
```

## Example output

```markdown
# She Saved Her Last Cookie for Daddy

**Hook:** Wait for the hug at the end
**Duration:** 20 seconds, vertical 9:16

## Scenes

### Scene 1 (0-5s)
Warm evening light. Daddy comes home tired; his little daughter
notices him before he notices her.

> Daughter: "Daddy... look at me."
...
```

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

New wholesome topics, moods and output formats are welcome. Please keep
dialogue in simple, exact English and add a test for any new behaviour.

## License

MIT — see [LICENSE](LICENSE).
