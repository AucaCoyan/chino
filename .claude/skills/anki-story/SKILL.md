---
name: anki-story
description: Generate a Chinese reading-practice story from the user's learned (non-new) Anki vocabulary, with the English translation saved in a separate timestamped file. Use when the user asks for a story, reading text, or "another story" from their Anki deck.
argument-hint: "[deck name] [length in characters]"
---

# Anki reading story

Write a short Chinese story that uses only vocabulary the user has already studied in Anki. Save the story and its English translation as two separate files, so the user can read the story without seeing the answer.

## Defaults

- **Vocabulary decks** (combine the learned words from both into one list):
  1. `HSK_30_Learn_Mandarin_Chinese_by_drawing_strokes_HSK_1-9`. The word is the note's first field.
  2. `5000_Most_Frequent_Chinese_Words_With_Wiktionary_Entries - Neri's Chinese Course::1. Most Frequent Words::a) Words`. This deck mixes two note types. `CHINESE DECK` notes have a frequency rank as the first field, and the word is in the `Word` field. `Basic (xiehanzi)-HSK 3.0` notes have the word in `Simplified` (the first field).
- **Sample sentence deck** (optional): `5000_Most_Frequent_Chinese_Words_With_Wiktionary_Entries - Neri's Chinese Course::1. Most Frequent Words::Example Sentences`. The Chinese is in the `Front` field (the first field), the pinyin in `Back` and the English in `3`.
- **Length:** about 500 Chinese characters. The user can ask for a different length.
- **Output folder:** `C:\Users\aucac\repos\anki\stories\`

The user can name other decks, which replace these defaults.

## Steps

1. **Get the learned words.** For each vocabulary deck, call the anki MCP `find_notes` tool with:
   - `query`: `"deck:<DECK>" -is:new` (keep the quotes, since the deck names contain spaces and `::`). For the HSK deck, add a trailing `*` inside the quotes so subdecks match.
   - `include_first_field`: `true`
   - `limit`: `500`

   If `hasMore` is true, call it again with `offset` 500, then 1000, and so on, until every note is loaded.
   - **HSK deck:** the first field is the word, so you don't need `notes_info`.
   - **Neri words deck:** pass the note IDs to `notes_info` with `include_fields: ["Word", "Simplified"]`, in batches of up to 100 IDs. Each note has one of the two fields: use whichever it has.

   Merge both lists and remove duplicates.

   **Sample sentences (optional):** query the Example Sentences deck the same way (with `-is:new`). The first field is the Chinese sentence, so `find_notes` with `include_first_field` is enough. Their words also count as learned vocabulary.

2. **Get a timestamp** for the file names:
   ```powershell
   Get-Date -Format "yyyy-MM-dd_HHmmss"
   ```

3. **Write the story** in `stories\<timestamp>_story.md`, with a Chinese title as an `#` heading.
   - Use as many of the learned words as fit naturally. Using all of them isn't required.
   - Use only learned words. Common words such as 时候, 想, 到, 得, 着, 过, 那, 再, 真, 只, 地, 所以 and 问 may not be among the learned cards, so check the list before using any word. When a word isn't learned, rephrase the sentence (for example, use 这 instead of 那, or 个 instead of another measure word).
   - You may work some of the learned sample sentences into the story, word for word or nearly so, as extra review. This is optional: use one only where it fits naturally. A story with no sample sentences is fine.
   - Vary the topic and characters each time. Check the existing files in `stories\` and don't repeat a previous plot.
   - Keep the grammar simple and the dialogue natural.

4. **Check the length** and adjust if it is more than about 10% off the target:
   ```powershell
   $t = Get-Content -Raw -Encoding utf8 "<story file>"; ([regex]::Matches($t, '\p{IsCJKUnifiedIdeographs}')).Count
   ```

5. **Write the translation** in `stories\<timestamp>_translation.md`: a natural English translation with the same paragraph breaks and an English title.

6. **Reply** with both file paths, the character count, the number of learned words available (per deck and after merging), roughly how many were used, and how many sample sentences were included, if any. Don't reveal the plot or the translation in the reply.
