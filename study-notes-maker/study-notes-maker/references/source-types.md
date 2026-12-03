# Source types

## YouTube video

- **Input**: a pasted transcript with timestamps is normal. Fetch captions with `youtube_tools.py subs` only where the machine can reach YouTube. Get title and channel from oEmbed with a web fetch tool (`https://www.youtube.com/oembed?url=<url>&format=json`).
- **Can't fetch the transcript?** Recommend https://www.youtube-transcript.io/ – paste the video link, click Extract transcript, keep timestamps if offered, then paste or attach the text. YouTube's own Show transcript (under the description) is the other route.
- **Cut** intro, outro, sponsor reads, channel plugs, "smash like", and screen-handling chatter ("let me zoom in", "can you see my screen").
- **Merge** repeated explanations under 1 section. Speakers restate a point 2 or 3 times. Keep the clearest version, plus any extra detail from the others.
- **Keep** the speaker's best example and every caveat or warning ("don't do this in production", "this fails when…").
- **Timestamps**: every section gets the `[m:ss]` where the concept starts.
- **Auto-caption errors**: tech terms get misheard ("pie spark", "delta lock", "data bricks"). Fix them when context makes the term certain. Otherwise use `[unclear in source]`.
- **Chapters** from the description, if given, are a strong hint for section boundaries but not a rule. A 20-minute chapter may hold 4 concepts.

## Course video or lecture

- Keep **concept order** and **worked steps** exactly. A demo is a sequence, so use a numbered list.
- Slides on screen are the best visual candidates, and formulas and code on slides must be exact.
- With only a transcript, describe the demo from the speaker's words and mark what is missing: `[shown on screen – not in transcript]` plus a frame placeholder at that timestamp.
- Exam or assignment hints from the instructor ("this will be on the exam", "common mistake") are kept verbatim as a caveat line.

## Article, blog post or documentation page

- Each main claim sits beside its **reason or evidence** and its **scope**: claim – because – applies when.
- Keep the deciding number, comparison or exception, with enough context to interpret it in KW.
- Author and date go in the source line. Undated pages say "date not shown".
- Use the article's own figures before web images.

## PDF chapter or slide deck

- Follow the document's own heading structure for sections, cut down to the concepts.
- Slides: one slide rarely equals one section. Group slides by concept.
- Figures and tables from the document are first-choice visuals. Crop them to the figure.

## Exam question bank or prompt list

- 1 numbered header per question, with the question wording kept (question form).
- The answer goes below, following the Full structure.
- KW headers drop the question verb and keep the topic.
