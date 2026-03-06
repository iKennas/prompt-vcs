# prompt-vcs

Version control for LLM prompts. Snapshots every prompt you commit into a
content-addressed store, shows you a word-level diff between any two versions,
and runs a quick benchmark so you can see whether a change actually helped
before you ship it.

I kept reverting prompt tweaks in a Notion doc and losing track of which
version was "the good one", so this is basically git for the one file that
matters.

## Install

```bash
pip install -e .
```

## Use

```bash
# save a version
pvcs commit summarizer prompts/summarize.txt -m "tighten the tone"

# history
pvcs log summarizer

# what changed between the last two?
pvcs diff summarizer HEAD~1 HEAD

# run the prompt against a model and record latency + a cheap score
pvcs bench summarizer HEAD --input samples/article.txt
```

Versions are stored under `.pvcs/` next to your repo. Each commit is keyed by
the sha1 of its content, so committing the same text twice is a no-op.

## Models

`bench` talks to an OpenAI-compatible endpoint. Point it wherever you like:

```bash
export PVCS_BASE_URL=http://localhost:11434/v1   # ollama
export PVCS_MODEL=llama3.2
```

If no key is set it falls back to a deterministic offline stub so the tests
(and a demo) run without network.

## License

MIT
