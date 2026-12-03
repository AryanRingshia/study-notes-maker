# Study Notes Maker

A Claude skill that turns a YouTube video, course lecture, article, PDF or slide deck into **2 Word documents** you can study from:

| | What it is | How you use it |
|---|---|---|
| **Full Notes** | Clean notes, like a sharp student wrote them while the teacher taught | Read aloud to learn the topic |
| **KW (keywords)** | Only the key words and most important ideas from Full | Glance at the cues and rebuild the explanation aloud |

Both come with yellow highlights on the cue words, mnemonics for lists, comparison tables, and pictures or diagrams placed right under the idea they explain.

| Full Notes | KW |
|---|---|
| ![Full Notes preview](examples/preview-full.png) | ![KW preview](examples/preview-kw.png) |

The full example (a 6-hour Delta Lake course) is in [`examples/delta-lake-masterclass`](examples/delta-lake-masterclass).

---

## Install

### Claude app (claude.ai, desktop or mobile)

1. Turn on **Settings → Capabilities → Code execution and file creation**.
2. Download **`study-notes-maker.zip`** from this repo's [Releases](../../releases) page. Don't unzip it.
3. Go to **Customize → Skills**, click **+**, then **Create skill → Upload a skill**, and pick the ZIP.
4. Make sure the skill is toggled on.

Skills work on Free, Pro, Max, Ultra, Team and Enterprise plans. On Team and Enterprise, an admin may need to allow uploads. See Anthropic's guide: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Claude Code

Copy the `study-notes-maker` folder into your personal skills folder:

```bash
git clone https://github.com/<your-username>/study-notes-maker.git
mkdir -p ~/.claude/skills
cp -r study-notes-maker/study-notes-maker ~/.claude/skills/
```

The skill builds Word files with the `docx` npm package. If it's missing, Claude runs `npm install docx` for you.

---

## Use it

Start a chat and ask in plain words, for example:

- "Make study notes from this transcript" (attach the transcript)
- "Make Full and KW notes from this article: <link>"
- "Notes from this lecture PDF, frame @ 12:30 for the architecture slide" (attach the PDF)

By default the notes use the **built-in style**: terse, read-aloud notes with dashes, few articles, highlights and mnemonics.

**Want your own style?** Attach 1 to 3 of your own notes (.docx or .pdf) and say "use my notes as the style". Claude studies them, writes a `style-profile.md`, and copies your habits. Keep that file and attach it next time to skip the analysis.

### Getting a YouTube transcript

Claude often can't reach YouTube directly. If it can't fetch the transcript:

1. Go to [youtube-transcript.io](https://www.youtube-transcript.io/).
2. Paste the video link and click **Extract transcript**.
3. Keep the timestamps if offered, so the notes can link back to each moment in the video.
4. Copy or download the transcript and paste or attach it in your chat with Claude.

YouTube's own **Show transcript** button, under the video description, works too.

---

## Good to know

- **Notes come only from your source.** Nothing is added from outside. Anything garbled is marked `[unclear in source]` instead of guessed.
- **Pictures.** Claude can't grab video frames or download web images from its cloud workspace. Where a picture belongs, it draws a simple diagram from what the teacher described, or leaves a highlighted placeholder with a timestamp link and an image-search link so you can paste one in. Attach screenshots or the video file and it uses those instead.
- **Long videos** are done in batches. You get a preview after the first hour so you can correct the style early.

---

## What's in this repo

```
study-notes-maker/            the skill (this is what gets installed)
├── SKILL.md                  workflow Claude follows
├── references/               style rules, visuals, source types, file format
└── scripts/                  transcript parser, Word builder, quality check, style analyzer
examples/
└── delta-lake-masterclass/   sample Full + KW notes and the notes.json that built them
docs/                         the note requirements, as Full + KW documents
```

## Version

**v1.0.0**: first version.

## Credits

The example notes summarize [Delta Lake Masterclass | Azure Databricks | PySpark | From Zero-To-Expert](https://youtu.be/8IjCyvyAPpM) by Afaque Ahmad. Watch the original; the notes are a study aid, not a replacement.
