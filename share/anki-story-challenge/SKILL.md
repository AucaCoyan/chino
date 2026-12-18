---
name: anki-story-challenge
description: Generate a harder Chinese reading story (i+1 level) from the user's Anki vocabulary, built from learned words plus about 10 upcoming new words from the front of their new-card queue, with the English translation and a glossary of the new words in a separate timestamped file. Use when the user asks for a challenge story, a harder story, or a story with new words.
---

# Anki challenge story

Write a Chinese story that is a little above the user's level: mostly words they already know, plus about 10 words they haven't studied yet, taken from the front of their new-card queue. The goal is a text that takes some effort but stays readable from context.

## Defaults (edit these)

- **Vocabulary decks** (known words come from all of them):
  - `YOUR DECK NAME HERE`
- **Target deck** (new words come only from this one): `YOUR DECK NAME HERE`
- **Number of target words:** about 10.
- **Length:** about 500 Chinese characters.
- **Output folder:** `stories/` in the current directory. Create it if it doesn't exist.

Use deck names exactly as they appear in Anki, including any `::` for subdecks. The user can ask for a different number of target words or a different length.

## Steps

1. **Get the known words.** For each vocabulary deck, search with the Anki MCP `find_notes` tool:
   - `query`: `"deck:<DECK>*" -is:new` (keep the quotes, since deck names can contain spaces; the `*` includes subdecks)
   - `include_first_field`: `true`
   - `limit`: `500`

   If `hasMore` is true, repeat with `offset` 500, 1000 and so on until every note is loaded.

   Usually the first field is the Chinese word. If the first fields don't look like Chinese words (for example, numbers), call `notes_info` on a few notes to find the field that holds the word, then read that field for all notes (`include_fields`, up to 100 IDs per call). A deck can mix note types, so check each type.

   Merge the lists and remove duplicates.

2. **Get the target words** from the front of the target deck's new-card queue. Queue positions aren't consecutive (they can be 1, 3, 4, 10, 15...), and `find_notes` doesn't sort by position, so search by position threshold:
   - `query`: `"deck:<TARGET DECK>*" is:new -is:suspended -is:buried prop:pos<=N`
   - `include_first_field`: `true`

   Start with `N` = 20 and double it until the search returns at least 10 notes. If it returns many more than 10 (more than about 13), lower `N` step by step (halfway between the last too-small and too-large values) until you get about 10.

   If the deck has fewer than 10 new cards left, use however many there are. If it has none, tell the user and write a story with known words only.

3. **Get a timestamp** in the format `YYYY-MM-DD_HHMMSS` from the system clock, using a shell command that fits the user's system.

4. **Write the story** in `stories/<timestamp>_challenge.md`, with a Chinese title as an `#` heading.
   - Use each target word **2 or 3 times**, in situations where its meaning can be guessed from context. Seeing a word several times is what makes it stick.
   - Write everything else with known words. Besides the targets, don't add other words the user hasn't learned. If a sentence needs one, rephrase it.
   - The story must read as natural Chinese. If a target word can't be used naturally, leave it out rather than force it, and mention that in the reply.
   - Vary the topic and characters each time. Check the existing files in `stories/` and don't repeat a previous plot.
   - Don't mark the target words in the story (no bold or brackets). The user should have to work them out.

5. **Check the text before saving it for good.** Go through the story sentence by sentence and list every word that is neither a known word nor a target word. Rewrite those sentences, then check again. LLMs often slip in extra words, so do this carefully and don't skip it.

6. **Check the length.** Count the Chinese characters in the story with a short script or shell command, not by estimating. Adjust the story if it is more than about 10% off the target.

7. **Write the answers** in `stories/<timestamp>_challenge_translation.md`:
   - an English title and a natural English translation, with the same paragraph breaks
   - after the translation, a **glossary** of the target words: the word, pinyin, meaning, and how many times it appears in the story

8. **Reply** with both file paths, the character count and the number of target words used. Don't list the target words or reveal the plot in the reply, so the user can try the story without help. If a target was left out, or any word outside the lists remained, say how many, without naming them.
