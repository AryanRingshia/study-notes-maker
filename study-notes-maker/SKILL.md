---
name: study-notes-maker
description: Turns any study source (YouTube video or transcript, course lecture, article, PDF chapter, slides, exam question bank) into two-document study notes - a Full Notes .docx for explaining aloud and a KW (keywords) .docx for rebuilding the answer aloud - written like a student taking notes while a teacher teaches, with mnemonics and visuals under each concept and yellow cue highlights in KW, in a built-in style or the user's own style learned from their example notes. Use whenever the user shares a transcript, video link, lecture, article or document and asks for notes, study notes, revision notes, KW or keyword notes, exam prep notes, or says "make notes from this", even if they never say Full or KW.
license: MIT
compatibility: Works with any agent that supports Agent Skills and can run code. Needs Python 3 with python-docx (or Node with the docx package). Optional - ffmpeg and yt-dlp for video frames, mermaid-cli for diagrams, LibreOffice for previews.
metadata:
  version: "1.0.0"
  author: AryanRingshia
  repository: https://github.com/AryanRingshia/study-notes-maker
---

# Study notes maker

Every source becomes **2 Word files**: `<Topic>_Full.docx` and `<Topic>_KW.docx`.

- **Full** – read aloud to learn the topic. It must let the user explain the topic with the source closed.
- **KW** – glance at the cue words and rebuild the same explanation aloud. It is cut from Full and adds nothing new.

## Mindset: a student taking notes while the teacher teaches

Write the way a sharp student writes notes while watching a teacher. That one picture settles most choices:

- **Follow the teaching.** Note what is taught, in the order it is taught. This is not a transcript and not a textbook rewrite.
- **Catch what the teacher stresses.** Definitions, "this is important", warnings, the example they lean on, the comparison they draw, the mistake they warn against.
- **Skip what a student would not write down.** Greetings, setup chatter, clicking around, restating the same point, plugs.
- **Concise and easy to read.** Plain human language that a classmate could read aloud without stumbling. Short lines, simple words, the teacher's own plain terms over formal paraphrase. Use symbols only where they read naturally aloud (`+`, `/`, `→`, `=`).
- **Full** is the student's clean notes from the lecture. **KW** is the same student's margin cues for revision.

Both files come from one JSON file, `notes.json`, built by `scripts/build_notes.py`. That single source is what keeps the two documents in step: same topics, same order, same mnemonics. Never write the .docx by hand.

## Files in this skill

| File | Read when |
|---|---|
| `references/style-full.md` | Before writing any Full section. Built-in voice, structure, cue marks, mnemonics, worked examples |
| `references/style-kw.md` | Before cutting KW from Full |
| `references/style-profile.md` | When the user gives their own example notes. Template for their style profile |
| `references/visuals.md` | Before adding any image, frame, diagram or placeholder |
| `references/source-types.md` | At the start, for the rules of the source type in hand |
| `references/notes-format.md` | Before writing `notes.json`. Block types, inline markup, page and style options |
| `scripts/analyze_notes.py` | Measure habits in the user's example notes (.docx or .pdf) |
| `scripts/parse_transcript.py` | Pasted or attached transcript, SRT or VTT |
| `scripts/youtube_tools.py` | Captions or frames from a video URL or video file, when the machine can reach it |
| `scripts/build_notes.py` | Build both .docx files from `notes.json` (Python + python-docx) |
| `scripts/build_notes.js` | Same build with Node + docx, for agents without python-docx |
| `scripts/qa_check.py` | Check `notes.json` against the rules before delivery |

## Workflow

### 0. Style reference

**Default: the built-in style. Do not ask about style.** Follow `references/style-full.md` and `references/style-kw.md` as written.

Switch to the user's own style only when they ask for it:

- **They attach a `style-profile.md`** → use it directly, no analysis.
- **They attach example notes and say to use their style** ("use my notes as the style", "match how I write") → run `python3 scripts/analyze_notes.py <files>`, read the notes themselves (open PDF pages as images to see highlights and layout), and fill `references/style-profile.md` into `style-profile.md` in the work folder. Show the user a 5-line summary of what you will copy, then follow the profile wherever it differs from the built-in style. If their notes have no KW version, ask whether they want KW at all. Tell them to keep `style-profile.md` and attach it next time.
- **They attach notes without saying why** → ask once whether these are the source to make notes from or style examples to copy.

Rules that hold in every style: notes come from the source only, KW is cut from Full and adds nothing new, mnemonic letters match their list, and visuals sit under the point they explain.

### 1. Take stock of the source

- Name the source type (YouTube, course video, article, PDF or slides, exam bank) and read its section in `references/source-types.md`.
- Collect the source line: title, author or channel, date, length, link. For YouTube, the oEmbed endpoint gives title and channel through any web fetch tool: `https://www.youtube.com/oembed?url=<video url>&format=json`. Leave out any field you cannot confirm rather than guessing it.
- Note any frames the user asked for (for example `frame @ 14:20 – transaction log folder`) and any screenshots or video file they attached.
- **Get the words of the source.** Never write notes from memory of what a video probably says.
  - Try `scripts/youtube_tools.py subs` only where the machine can reach YouTube (a linked computer, or a session whose network allows it). Cloud workspaces usually cannot.
  - **If the transcript cannot be fetched**, tell the user plainly and recommend **https://www.youtube-transcript.io/**: paste the video link, click **Extract transcript**, keep timestamps if the site offers them, then copy or download the text and paste or attach it here. YouTube's own **Show transcript** (under the video description) works too.
  - Timestamps let every section link back to its moment in the video. A transcript without them still works. Set `"no_timestamps": true` in `source` and leave section timestamps empty rather than guessing.

### 2. Parse and read the whole source

- For transcripts, run `python3 scripts/parse_transcript.py <file> --out <workdir>`. It writes `segments.json` and `transcript_merged.txt` (one `[m:ss]` paragraph about every 45 seconds).
- Read the entire source before writing. Teachers circle back: a term defined at 05:00 often gets its caveat at 40:00, and that caveat belongs beside the definition.

### 3. Outline

Write a topic outline in source order before any notes:

- 1 section per concept taught, not 1 per minute of video.
- Each section gets a header (question form when the source poses a question, topic form otherwise), the `[m:ss]` where the concept starts, and a short list of what it covers.
- Mark repeated explanations to merge, and the filler to drop.
- Mark where visuals belong. See `references/visuals.md`.
- For a long source (over about 40 minutes), keep the outline in `outline.md` in the work folder and write sections in batches. Each batch is its own file listed in `section_files` in `notes.json`. About 1 hour of video per batch works well: read that stretch, write its sections, run QA, then read on.
- For a long source, build and send a **preview after the first batch** so the user can correct the style before the rest is written.

### 4. Write Full

Follow the style profile if there is one, otherwise `references/style-full.md`. The parts that make or break the notes:

- **Plain, read-aloud voice.** Built-in style: term first, near-zero articles, spaced en dash as the pause, 1 idea per line.
- **Keep everything that changes the answer**: not, only, unless, if, may, exact values, units, order of steps.
- **Mark the cue words** with `==…==`: the words that would bring back the answer on the next pass. KW is built from these. Full shows them as plain text (no yellow), so it stays clean to read aloud. Only KW shows them in yellow.
- **A mnemonic for every list of 3 or more items worth recalling.** Letters in item order, letter count equal to item count.
- **Abbreviations**: define at first use, like `Delta Lake (DL)`, and list each one in `abbreviations` in `notes.json`.
- **Source-faithful**: no facts from outside the source. Garbled or misheard and context cannot settle it → `[unclear in source]`.

### 5. Cut KW from Full

Follow `references/style-kw.md` (or the profile). Keep **only the key words and the most important ideas**: terms, mnemonics, the core of how it works, deciding comparisons, testable caveats and key thresholds. Drop supporting detail, lab mechanics and demo numbers that are not the point. If something looks missing from Full, fix Full first. KW must never hold a fact that Full does not.

### 6. Visuals

Follow `references/visuals.md`. Order of preference: frame at a timestamp the user asked for, frame at the clearest moment, figure from the source itself, a screenshot the user attached, a web image, a diagram drawn from what the source says. When no image can be had, put a **placeholder** in its place. Never skip a visual silently.

### 7. Build

```bash
python3 scripts/build_notes.py <workdir>/notes.json <outdir>
```

Writes `<Topic>_Full.docx` and `<Topic>_KW.docx`. Needs python-docx: if it is missing, run `pip install python-docx`. Where Python packages can't be installed but Node can run, use the same input with `node scripts/build_notes.js <workdir>/notes.json <outdir>` (needs the `docx` npm package).

### 8. Check

```bash
python3 scripts/qa_check.py <workdir>/notes.json
```

- Fix every ERROR: em dashes (unless the profile allows them), mnemonic letters that do not match their list, KW mnemonics missing from Full, missing image files.
- Read every WARN and fix the real ones: KW words not found in Full (possible new fact), articles, undefined abbreviations, long captions, sections without timestamps.
- The check deliberately has no length or highlight-percentage targets. Judge by importance, not size.
- If the environment can render documents (for example LibreOffice to PDF, then `pdftoppm`), look at the first pages of both files. Otherwise open the .docx text and check the structure.

### 9. Deliver

- Send both files together. In the reply give 1 line on what the notes cover, the number of placeholders and what they need, and any `[unclear in source]` spots.
- No recap of the steps.

## Judgment calls

- **Importance, not size.** Full keeps every important idea and drops filler, repetition and mechanics. KW keeps only key words and the most important ideas. No word-count or percentage targets: never pad or trim to hit a size, and never report one as a measure of quality.
- **Code in videos.** Transcripts carry only what was said, not what was on screen. Write a code block only for syntax the speaker actually states. Where code, a property name or a setting was only shown, describe what it does in a line, add `[shown on screen – not in transcript]` as a note, and add a frame placeholder at that timestamp.
- **Code style.** Follow coding conventions the user has stated or their example notes show, where they do not change meaning (for example `import pyspark.sql.functions as F`).
- **Speaker contradictions and loose numbers.** When the speaker contradicts themself or hedges ("maybe 100-ish"), write what they said and add `[unclear in source]`. When a rounded claim ("close to 6 times faster") can be checked from the speaker's own numbers (785 ms vs 144 ms), give the computed figure and the speaker's wording side by side.
- **Summary sections.** A closing comparison table across earlier sections is welcome when the source covers several related techniques. Mark the section `"summary": true`, say it adds no new content, and give it no timestamp.
- **Who wins.** An explicit instruction from the user beats the style profile, and the profile beats the built-in style.
