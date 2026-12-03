# Visuals

The user learns visually. A good image under the right line replaces a paragraph. A wrong or decorative one is noise.

## When a concept gets a visual

Add one for: architecture or structure, process, flow or lifecycle, chart or curve, matrix or grid, formula, code output, folder or file layout, anything spatial.

Do not add one for: speaker-on-camera frames, title cards, decorative stock photos, or a picture that only repeats a line of text.

## Placement and size

- **Directly under the line it explains.** Never grouped at the end.
- **2 related visuals side by side** (formula + graph, before + after): use an `imgs` block.
- **Width**: default 3.3 in. Full width (6.3 in) only for wide slides, tables and architecture diagrams. Labels must be readable at 100% zoom.
- **Caption**: 1 line, small grey, 12 words at most: what to notice + source. Video: the builder appends the `[m:ss]` link when you give `timestamp`. Web: link the page title.
- **Alt text**: what the image shows. Never "A picture containing…".

## Where images come from, in order of preference

1. **Frame at a timestamp the user asked for** (`frame @ 14:20 – transaction log folder`). It goes under the matching concept.
2. **Frame at the clearest moment** for the concept: a slide, diagram, code, whiteboard or notebook output on screen. Pick a moment a few seconds after the speaker starts on the concept, once the screen has settled.
3. **Figure from the source itself**: an article's own diagram, a PDF figure, a slide in the deck.
4. **Screenshot the user attached.** Match it to its concept by content and by any timestamp in the file name.
5. **Web image** found by topic search: a diagram over a photo, from a reputable page (official docs, well-known references). Credit the page in the caption.
6. **Diagram drawn from the source** with Mermaid, when the source describes a flow, hierarchy or sequence clearly in words and no image is available. Draw only what the source says. Caption it `Drawn from source – [m:ss]`.

## What the current machine can do

Check what is possible before planning visuals, so the plan is honest.

| Capability | How to check | Tool |
|---|---|---|
| Frames from a YouTube URL | `python3 scripts/youtube_tools.py check` exits 0 | `youtube_tools.py frames --url <url> --at 14:20 --at 31:05 --out frames/` |
| Frames from an attached video file | ffmpeg present (`which ffmpeg`) | `youtube_tools.py frames --file <video> --at 14:20 --out frames/` |
| Web images as files | the shell can reach the image host (`curl -sI <image url>` gives 200) | download into `images/` |
| Mermaid diagrams | `which mmdc` | `mmdc -i d.mmd -o d.png -b white -w 1400` (add `-p puppeteer.json` with `{"args":["--no-sandbox"]}` when running as root) |

Cloud workspaces usually **cannot reach YouTube or Google**, and an image search tool that only shows pictures in the chat gives no file to embed. In that case:
- Use the user's attached screenshots or video file if there are any.
- Draw Mermaid diagrams for flows and hierarchies the source spells out.
- Put a **placeholder** everywhere else.

On a linked computer with a shell, `youtube_tools.py` can run there if yt-dlp and ffmpeg are installed or install with 1 command. Do not write installers into the user's folders.

## Drawing Mermaid diagrams that stay readable

- Aim for an aspect ratio between about 0.7 and 2 (width ÷ height). A long left-to-right chain renders as a thin strip whose text shrinks to unreadable size once it fits the page width.
- Wrap long chains: use `flowchart TB`, or put 2 `direction LR` subgraphs inside a `flowchart TB` to get 2 rows.
- Keep node text to 2 short lines with `<br/>`. Put detail in the notes, not in the boxes.
- Render with `-w 900 -s 2`, then check the size with PIL before embedding. Look at the PNG once.
- `sequenceDiagram` suits request / response flows such as a version check and retry. `flowchart` suits structures, pipelines and before / after comparisons (2 subgraphs).
- Width in the notes: 3.3–3.5 in for square diagrams, up to 5.6 in for wide 2-row ones. In KW, about 80% of the Full width.

An image search tool that only displays results in the chat does not give a file to embed, so it does not count as a web image source.

## Placeholders

A `placeholder` block marks a visual that should exist but could not be fetched. The builder renders a highlighted line:

`[Visual – transaction log folder with JSON commit files – 14:20 ▶ link]`

Give `what` (what it should show), plus `timestamp` for a video frame or `search` for a web image. The builder turns `search` into a Google Images link the user can click, then paste the image in place. Placeholders keep the gap visible so the user can fill it in a minute, instead of discovering it during revision.

## KW visuals

Keep formulas, architecture and flow diagrams, and any visual a KW cue depends on. Drop duplicates and example screenshots. Shorten the caption to a cue. Placeholders carry over when the visual would be kept.
