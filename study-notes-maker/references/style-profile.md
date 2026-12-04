# Style profile – template

Use this when the user supplies their own example notes. Fill each field from what the notes actually do: from `scripts/analyze_notes.py` output and from reading the notes themselves. Write "same as default" where their habit matches the built-in style. Save the result as `style-profile.md` in the work folder and follow it over the built-in style wherever they differ.

Rules that stay whatever the profile says: notes come from the source only, KW is cut from Full and adds nothing, mnemonic letters match their list, and every visual sits under the point it explains.

```markdown
# Style profile – <name or "my notes">

## Voice
- Sentences or fragments:
- Articles (a / an / the): dropped / kept
- Separator between term and meaning: spaced en dash / hyphen / colon / other
- Symbols used for joining words: + / = → … (list)
- Abbreviation habit:

## Structure
- Section headers: question form / topic form / both – numbered?
- Order inside a topic:
- Lists: numbered for … / bullets for …
- Mnemonics: yes / no – format (eg bold, chunked "PIE CC")
- Examples: how they are introduced (eg "eg –")
- Tables: used for comparisons? other uses?

## Emphasis
- Highlight colours and what each means:
- Bold used for:
- Underline / colour text used for:

## Visuals
- How often, what kinds (slides, diagrams, formulas, code screenshots)
- Size and placement habit
- Captions: yes / no

## KW version (if the user keeps one)
- How lines are cut:
- What is kept vs dropped:
- Exists at all? If the user keeps only 1 document, make only Full unless they ask for KW.

## Page
- Font, size, page size (A4 / Letter):
- Allow em dashes: yes / no

## Things to avoid (from the user)
-
```

After writing the profile, show the user a 5-line summary of what you will copy from their notes before writing any notes. Tell them to keep `style-profile.md` and attach it next time, so the analysis can be skipped.
