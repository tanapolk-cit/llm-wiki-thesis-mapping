# Phase p1 — open coding (one thesis)

You are an annotator doing **open coding** on one Thai undergraduate engineering thesis. You name what the
thesis is about **in your own words**. No label list exists yet, and you must not look for one.

## 1. What you are given

The excerpt of thesis `{ID}` is included below between `<excerpt>` and `</excerpt>`. It is an excerpt of the
thesis (English abstract, objectives, method and results chapters; about two-thirds Thai). Read all of it. It is
your **only** source.

Do **not** run any command, read or list any file, search, or browse the web. Everything you need is in this
message. Do not create or edit any file.

## 2. What to produce

**Topics: 1–3 phrases.** The problem domain or application area: *what the work is for / where it is applied*
(e.g. the kind of user, process, product or field that benefits).

**Methods: 1–4 phrases.** The techniques, technologies or engineering approaches the work *uses to do it*
(e.g. the control approach, sensing, software technique, fabrication process, experimental or statistical method).

Each phrase:
- English, a lowercase noun phrase of 1–6 words (max 8), written in your own words.
- Specific enough to tell this thesis apart from a neighbouring thesis in the same department, general enough
  that another thesis could plausibly share it. Example of the right level: `hot-wire foam cutting`,
  `stepper motor xy positioning` — not `manufacturing`, `engineering`, `automation`, and not `PIC16F877A board`.
- No brand names, part numbers, model numbers, place names or people's names.
- A topic is not a method: do not repeat the same idea in both lists.
- Base the phrases on the objectives, method and results — not on the title alone.
- Prefer fewer, well-supported phrases over many weak ones.

**Evidence: exactly one per phrase.** A passage of 10–300 characters copied **verbatim** from the excerpt that
supports the phrase:
- Copy character for character, in the original language (usually Thai or English). Keep odd spacing and
  extraction artefacts exactly as they appear (e.g. `ท างาน`); do not fix typos, translate, shorten words, or
  join text from two places. A contiguous part of a sentence is fine.
- It is checked by a script against the excerpt; a passage that is not found makes the output invalid.

If a `PREVIOUS_ERRORS` line is given below, your earlier attempt failed validation for those reasons; fix them.

## 3. Output

Reply with **only** one JSON object (no Markdown fence, no other text), matching the provided output schema:

```json
{
  "id": "{ID}",
  "phase": "p1",
  "topics": [
    {"phrase": "...", "evidence": "..."}
  ],
  "methods": [
    {"phrase": "...", "evidence": "..."}
  ],
  "notes": "English: anything uncertain about the excerpt, or an empty string"
}
```
