---
name: anki-story-challenge
description: Generate a harder Chinese reading story (i+1 level) from the user's Anki vocabulary, built from learned words plus about 10 upcoming new words from the HSK deck's new-card queue, with the English translation and a glossary of the new words in a separate timestamped file. Use when the user asks for a challenge story, a harder story, or a story with new words.
argument-hint: "[number of new words] [length in characters]"
---

# Anki challenge story

Write a Chinese story that is a little above the user's level: mostly words they already know, plus about 10 words they haven't studied yet, taken from the front of their HSK new-card queue. The goal is a text that takes some effort but stays readable from context.

## Defaults

- **Known words:** the learned (non-new) words, gathered exactly as in the `anki-story` skill (`C:\Users\aucac\repos\anki\.claude\skills\anki-story\SKILL.md`, step 1). That includes the HSK deck, Neri's "a) Words" deck and the optional sample sentences.
- **Target words:** about 10 new cards from `HSK_30_Learn_Mandarin_Chinese_by_drawing_strokes_HSK_1-9` only. Don't take targets from other decks.
- **Length:** about 500 Chinese characters.
- **Output folder:** `C:\Users\aucac\repos\anki\stories\`

The user can ask for a different number of target words or a different length.

## Steps

1. **Get the known words** as in the `anki-story` skill.

2. **Get the target words** from the front of the HSK new-card queue. Queue positions are not consecutive (they can be 1, 3, 4, 10, 15...), and `find_notes` doesn't sort by position, so search by position threshold with `find_notes`:
   - `query`: `"deck:HSK_30_Learn_Mandarin_Chinese_by_drawing_strokes_HSK_1-9*" is:new -is:suspended -is:buried prop:pos<=N`
   - `include_first_field`: `true` (the first field is the word)

   Start with `N` = 20 and double it until the search returns at least 10 notes. If it returns many more than 10 (more than about 13), lower `N` step by step (halfway between the last too-small and too-large values) until you get about 10.

   If the deck has fewer than 10 new cards left, use however many there are. If it has none, tell the user and offer a normal story with the `anki-story` skill instead.

3. **Get a timestamp** for the file names:
   ```powershell
   Get-Date -Format "yyyy-MM-dd_HHmmss"
   ```

4. **Write the story** in `stories\<timestamp>_challenge.md`, with a Chinese title as an `#` heading.
   - Use each target word **2 or 3 times**, in situations where its meaning can be guessed from context. Seeing a word several times is what makes it stick.
   - Write everything else with known words. Besides the targets, don't add other words the user hasn't learned. If a sentence needs one, rephrase it.
   - The story must read as natural Chinese. If a target word can't be used naturally, leave it out rather than force it, and mention that in the reply.
   - You may include learned sample sentences where they fit, as in the `anki-story` skill.
   - Vary the topic and characters each time. Check the existing files in `stories\` and don't repeat a previous plot.
   - Don't mark the target words in the story (no bold or brackets). The user should have to work them out.

5. **Check the text before saving it for good.** Go through the story sentence by sentence and list every word that is neither a known word nor a target word. Rewrite those sentences, then check again. LLMs often slip in extra words, so do this carefully and don't skip it.

6. **Check the length** and adjust if it is more than about 10% off the target:
   ```powershell
   $t = Get-Content -Raw -Encoding utf8 "<story file>"; ([regex]::Matches($t, '\p{IsCJKUnifiedIdeographs}')).Count
   ```

7. **Write the answers** in `stories\<timestamp>_challenge_translation.md`:
   - an English title and a natural English translation, with the same paragraph breaks
   - after the translation, a **glossary** of the target words: the word, pinyin, meaning, and how many times it appears in the story

8. **Reply** with both file paths, the character count and the number of target words used. Don't list the target words or reveal the plot in the reply, so the user can try the story without help. If a target was left out, or any word outside the lists remained, say how many, without naming them.
