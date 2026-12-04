# Study Notes Maker

An **Agent Skill** that turns a YouTube video, course lecture, article, PDF or slide deck into **2 Word documents** you can study from. It works with Claude, ChatGPT, Codex, Gemini CLI, GitHub Copilot, Cursor and any other agent that supports the open [Agent Skills](https://agentskills.io) format.

| | What it is | How you use it |
|---|---|---|
| **Full Notes** | Clean notes, like a sharp student wrote them while the teacher taught | Read aloud to learn the topic |
| **KW (keywords)** | Only the key words and most important ideas from Full | Glance at the cues and rebuild the explanation aloud |

Full stays clean for reading aloud. KW shows the cue words in yellow. Both have mnemonics for lists, comparison tables, and pictures or diagrams placed right under the idea they explain.

| Full Notes | KW |
|---|---|
| ![Full Notes preview](examples/preview-full.png) | ![KW preview](examples/preview-kw.png) |

The full example (a 6-hour Delta Lake course) is in [`examples/delta-lake-masterclass`](examples/delta-lake-masterclass).

---

## Install

Download **`study-notes-maker-v1.0.0.zip`** from this repo's [Releases](../../releases) page, then follow the steps for your agent.

### Claude app (claude.ai, desktop, mobile)

1. Turn on **Settings → Capabilities → Code execution and file creation**.
2. Go to **Customize → Skills**, click **+**, then **Create skill → Upload a skill**, and pick the ZIP (don't unzip it).
3. Make sure the skill is toggled on.

Guide: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### ChatGPT

- **Business, Enterprise, Edu and Healthcare workspaces**: in the sidebar open **Plugins → Skills**, select **Add → Upload from your computer**, and pick the ZIP. Guide: [Skills in ChatGPT](https://help.openai.com/en/articles/20001066).
- **Other plans**: see [No skill support?](#no-skill-support) below.

### Coding agents (Claude Code, Codex, Gemini CLI, GitHub Copilot, Cursor)

Unzip `study-notes-maker-v1.0.0.zip` and copy the `study-notes-maker` folder into your agent's skills folder:

| Agent | Personal skills folder |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex (CLI, IDE, ChatGPT desktop app) | `~/.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` or `~/.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` |

```bash
git clone https://github.com/AryanRingshia/study-notes-maker.git
mkdir -p ~/.agents/skills            # or ~/.claude/skills for Claude Code
cp -r study-notes-maker/study-notes-maker ~/.agents/skills/
```

Restart the agent if the skill doesn't show up.

### No skill support?

Any AI chat that can **read uploaded files and run code** can still use it:

1. Upload `study-notes-maker-v1.0.0.zip` and your source (transcript, PDF, article text).
2. Say: **"Unzip this and follow SKILL.md to make study notes from my file."**

### Requirements

The agent needs to run code. It builds the Word files with **Python + python-docx** (`pip install python-docx`), or with **Node + the docx package** if Python isn't available. Optional extras: `ffmpeg` and `yt-dlp` for video frames, `mermaid-cli` for diagrams.

---

## Use it

Ask in plain words, for example:

- "Make study notes from this transcript" (attach the transcript)
- "Make Full and KW notes from this article: <link>"
- "Notes from this lecture PDF, frame @ 12:30 for the architecture slide" (attach the PDF)

By default the notes use the **built-in style**: terse, read-aloud notes with dashes, few articles and mnemonics, with yellow cue words in KW only.

**Want your own style?** Attach 1 to 3 of your own notes (.docx or .pdf) and say "use my notes as the style". The agent studies them, writes a `style-profile.md`, and copies your habits. Keep that file and attach it next time to skip the analysis.

### Getting a YouTube transcript

Most AI agents can't reach YouTube directly. If yours can't fetch the transcript:

1. Go to [youtube-transcript.io](https://www.youtube-transcript.io/).
2. Paste the video link and click **Extract transcript**.
3. Keep the timestamps if offered, so the notes can link back to each moment in the video.
4. Copy or download the transcript and paste or attach it in your chat.

YouTube's own **Show transcript** button, under the video description, works too.

---

## Good to know

- **Notes come only from your source.** Nothing is added from outside. Anything garbled is marked `[unclear in source]` instead of guessed.
- **Pictures.** Cloud agents usually can't grab video frames or download web images. Where a picture belongs, the agent draws a simple diagram from what the teacher described, or leaves a shaded placeholder with a timestamp link and an image-search link so you can paste one in. Attach screenshots or the video file and it uses those instead.
- **Long videos** are done in batches. You get a preview after the first hour so you can correct the style early.

---

## What's in this repo

```
study-notes-maker/            the skill (this is what gets installed)
├── SKILL.md                  workflow the agent follows
├── references/               style rules, visuals, source types, file format
└── scripts/                  transcript parser, Word builders (Python + Node), quality check, style analyzer
examples/
└── delta-lake-masterclass/   sample Full + KW notes and the notes.json that built them
docs/                         the note requirements, as Full + KW documents
```

## Version

**v1.0.0**: first version.

## License

MIT. See [LICENSE](LICENSE).

## Credits

The example notes summarize [Delta Lake Masterclass | Azure Databricks | PySpark | From Zero-To-Expert](https://youtu.be/8IjCyvyAPpM) by Afaque Ahmad. Watch the original; the notes are a study aid, not a replacement.
