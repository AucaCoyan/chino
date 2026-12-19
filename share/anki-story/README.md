# Anki story generator

Generates short Chinese reading-practice stories using only the words you've already studied in Anki. The English translation goes in a separate file, so you can read the story first without seeing the answer. Each file name has the date and time, so you can generate as many stories per day as you like.

It works with Gemini CLI (or any AI client that supports MCP servers and can follow the `SKILL.md` instructions).

## What you need

- **Anki desktop**, with a deck you're studying.
- **The Anki add-on** from https://ankiweb.net/shared/info/124672614. It lets an AI read your Anki collection. In Anki, go to **Tools → Add-ons → Get Add-ons...**, enter the code `124672614`, then restart Anki.
- **Gemini CLI.** The Gemini web app can't reach Anki on your computer, so you need the CLI.

Anki must be open while you generate stories.

## Setup

### 1. Connect Gemini CLI to Anki

Add this to `~/.gemini/settings.json` (create the file if it doesn't exist; if it already has content, merge the `mcpServers` part in):

```json
{
  "mcpServers": {
    "anki": { "httpUrl": "http://127.0.0.1:3141/" }
  }
}
```

Start Gemini CLI and run `/mcp`. You should see `anki` listed with its tools. If not, check that Anki is open and the add-on is installed.

### 2. Install the skill

Copy the `anki-story` folder (with `SKILL.md` inside) to `~/.gemini/skills/`, so you end up with:

```
~/.gemini/skills/anki-story/SKILL.md
```

Then open `SKILL.md` and change the deck name under **Defaults** to the name of your own deck, exactly as it appears in Anki.

### 3. Optional: install the challenge skill

The `anki-story-challenge` skill writes harder stories. It uses your learned words plus about 10 new words from the front of your new-card queue, each repeated 2–3 times so you can guess them from context. The answers file includes a glossary of the new words.

Copy the `anki-story-challenge` folder to `~/.gemini/skills/` too:

```
~/.gemini/skills/anki-story-challenge/SKILL.md
```

Open its `SKILL.md` and fill in your deck names under **Defaults**: the vocabulary decks for your known words, and the target deck whose new cards supply the new words.

## Usage

In Gemini CLI, ask:

> Make me an Anki story

You can also ask for a different length or deck, for example "make me a 300-character story from my HSK 2 deck". The story and its translation are saved in a `stories/` folder in the directory where you started Gemini CLI.

For a harder story with new words, ask:

> Make me a challenge story

The new words aren't marked in the story. Try to work them out from context, then check the glossary at the end of the answers file.

## If your Gemini CLI doesn't recognize the skill

Support for `SKILL.md` skills depends on your Gemini CLI version. Updating it may fix this. If not, use one of these instead:

**Option A: a custom command.** Create `~/.gemini/commands/anki-story.toml` with this content, pasting the instructions from `SKILL.md` (everything below the `---` header) between the triple quotes:

```toml
description = "Generate a Chinese reading story from my learned Anki words"
prompt = """
(paste the SKILL.md instructions here)

Extra request from the user: {{args}}
"""
```

Then run `/anki-story` in Gemini CLI, optionally followed by a length or deck name.

**Option B: paste it.** Copy the contents of `SKILL.md` into the chat and ask for a story. It's plain instructions, so it works as long as the Anki tools are connected.

## Reading the story

The story is a plain text file, which works fine, but it's easier to read in a browser with [Tung](https://app.tung.so/). Tung lets you bring your own story, so you can paste the text of your `_story.md` file into it and read it there.

## Tips

- Only cards you've already studied are used (new cards are skipped), so the stories grow with you as you learn more words.
- A 500-character story can't use every word you know, so each story uses a different selection. Ask for several to cover more vocabulary.
