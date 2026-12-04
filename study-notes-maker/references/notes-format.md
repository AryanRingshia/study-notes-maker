# notes.json format

One JSON file drives both documents. `scripts/build_notes.py` (or `scripts/build_notes.js`) renders it and `scripts/qa_check.py` checks it.

## Top level

```json
{
  "topic": "Delta_Lake_Masterclass",
  "source": {
    "type": "youtube",
    "title": "Delta Lake Masterclass | Azure Databricks | PySpark | From Zero-To-Expert",
    "author": "Afaque Ahmad",
    "date": "",
    "length": "1:12:40",
    "url": "https://www.youtube.com/watch?v=VIDEO_ID"
  },
  "abbreviations": [
    {"short": "DL", "long": "Delta Lake"}
  ],
  "sections": [],
  "section_files": ["sections/01.json", "sections/02.json"]
}
```

- `topic` – the file name stem. Output is `<topic>_Full.docx` + `<topic>_KW.docx`. Letters, digits and underscores only.
- `source.type` – `youtube`, `course`, `article`, `pdf`, `slides` or `exam`. Leave any unknown field as `""`; it is then left off the source line.
- `source.no_timestamps` – `true` when the transcript has no timestamps. QA then skips the timestamp check.
- `page` – `"A4"` (default) or `"Letter"`.
- `style.allow_em_dash` – `true` only when the user's style profile uses em dashes. Default `false`: QA flags any em dash as an error.
- `style.full_highlights` – `true` only when the user's style profile highlights Full too. Default `false`: Full has no yellow, KW does.
- `abbreviations` – every short form the notes use. QA checks each one is defined at first use in Full, as `Long form (SHORT)`.
- `sections` and/or `section_files` – sections are rendered in order: inline `sections` first, then each file in `section_files`. A section file holds a JSON array of sections. Paths are relative to `notes.json`.

## Section

```json
{
  "id": "s03",
  "header": "3. How does transaction log work?",
  "kw_header": "Transaction log",
  "timestamp": "14:05",
  "full": [ ...blocks ],
  "kw":   [ ...blocks ]
}
```

- `header` – the Full header, with its number. `kw_header` – the bare topic for KW (falls back to `header`).
- `timestamp` – `m:ss` or `h:mm:ss`, where the concept starts. For YouTube the builder links it to that second of the video. Minutes past 59 are fine (`344:11`), the parser and builder convert them.
- `summary` – `true` for a closing summary section built from earlier sections. QA then skips the timestamp check for it.

## Inline markup (any text field)

| Markup | Renders |
|---|---|
| `**bold**` | bold |
| `==cue==` | Cue word. Yellow highlight in KW. Plain text in Full, unless `style.full_highlights` is `true` |
| `` `code` `` | Consolas |
| `[text](https://…)` | hyperlink |

These nest: `**==Forming==**` is bold and marked as a cue. Use the spaced en dash ` – ` as the separator, never an em dash.

## Blocks

| `t` | Fields | Use |
|---|---|---|
| `p` | `x` | A plain line |
| `b` | `x`, `l` (0 or 1) | A bullet. `l: 1` for a sub-bullet |
| `n` | `x`, `restart` | A numbered line. Consecutive `n` blocks continue 1 list; `restart: true` starts a new one |
| `list` | `style` (`n` or `b`), `intro`, `mnemonic`, `items` | A list with a mnemonic. Renders `intro – **MNEMONIC**`, then the items. An item is a string or `{"x": "...", "sub": ["...", "..."]}` |
| `table` | `rows`, `header` (default true), `widths` (inches, optional) | A table. The first row is the header |
| `code` | `x` (lines split on `\n`), `lang` | A monospace block |
| `formula` | `x`, `legend` (list) | A formula line in Cambria Math, then legend bullets |
| `img` | `path`, `alt`, `caption`, `width_in` (default 3.3), `timestamp`, `link` | An image with a caption under it |
| `imgs` | `images` (list of `{path, alt, width_in}`), `caption`, `timestamp`, `link` | Images side by side, sharing 1 caption |
| `placeholder` | `what`, `timestamp` and/or `search` | A visual still to paste in, shown as a shaded line |
| `note` | `x` | A small grey line, eg `[shown on screen – not in transcript]` |

Image `path` is relative to `notes.json`. PNG, JPEG and GIF are supported.

## Minimal example

```json
{
  "topic": "Team_Development",
  "source": {"type": "article", "title": "Team stages", "author": "", "date": "", "length": "", "url": ""},
  "abbreviations": [{"short": "P", "long": "Project"}],
  "sections": [
    {
      "id": "s01",
      "header": "1. What are stages of team development?",
      "kw_header": "Team development",
      "full": [
        {"t": "p", "x": "==Project (P)== teams pass through ==5 stages=="},
        {"t": "list", "style": "n", "intro": "5 stages", "mnemonic": "FSNPA", "items": [
          "**==Forming==** – members get ==acquainted== – set ==ground rules==",
          "**==Storming==** – ==internal conflict== – over ==who will control== group",
          "**==Norming==** – ==close relationships develop== – ==cohesiveness==",
          "**==Performing==** – energy moves to ==accomplishing== goals",
          "**==Adjourning==** – P teams only – ==wrapping up== P"
        ]}
      ],
      "kw": [
        {"t": "list", "style": "n", "intro": "", "mnemonic": "FSNPA", "items": [
          "**==Forming==** – ==acquainted – ground rules==",
          "**==Storming==** – ==internal conflict – who will control==",
          "**==Norming==** – ==close relationships – cohesiveness==",
          "**==Performing==** – ==accomplishing goals==",
          "**==Adjourning==** – ==wrapping up=="
        ]}
      ]
    }
  ]
}
```
