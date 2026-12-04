# KW – style

KW is read after studying Full. The user glances at the cues and rebuilds the explanation aloud. The test: **can the user rebuild the answer in order from these cues?**

KW is **cut from Full, never written fresh**. Every word in KW should be traceable to the same section of Full. If KW seems to need something Full lacks, add it to Full first.

**KW keeps only the key words and the most important ideas.** Decide by importance, never by size. There is no word-count or percentage target.

| Keep | Drop |
|---|---|
| Terms and their defining cue | Supporting detail that only explains a cue |
| Mnemonics and each item's term | Lab and demo mechanics: setup steps, table names, file names, UI paths |
| The core of how it works | Intermediate steps, unless the sequence is the idea |
| Deciding comparisons (X vs Y tables) | Demo timings and counts, unless the number is the point |
| Caveats and rules likely to be tested ("never use INSERT unless…") | Extra examples beyond the 1 named example |
| Key numbers and thresholds (default 168 hours, 1 GB target) | Restatements of a cue already given |

Test for each cue: **if this were missing, would the core answer fall apart when rebuilding it aloud?** If not, drop it.

## Rules

**Same skeleton.** Same sections, same order, same mnemonics, same abbreviations as Full. A section header becomes the bare topic (drop "Explain", "What is", "Describe"): `1. Define project. Explain need for PM` → `Project + need for PM`. Put it in `kw_header`.

**Dash chain.** Bold term, then the cues marked in Full joined by ` – `. Several Full lines collapse into 1 KW line. Keep the order the lines had in Full, because that order is the order of the spoken answer.

**Lists.**
- Mnemonic list: keep the mnemonic (identical string) and the items, each cut to **term + 1–3 cues**.
- Short unordered list: 1 line with ` / ` between items: `==Episodic== / ==continuous==`.

**Tables.** Keep them, with each cell cut to its marked cue.

**Examples.** Reduce to their name: `eg – used car`.

**Formulas.** Carry over unchanged, legend included when the variables are not obvious.

**Keep meaning words.** Keep the verb or qualifier where the meaning depends on it. `may not be unique`, not `may not – unique`. `not on past`, not `past`. A cue that can be read 2 ways will be rebuilt wrong under exam pressure.

**Readable cues.** KW reads like a student's margin notes: real words and short phrases you can say aloud, not codes or abbreviations invented on the spot. Use only abbreviations that Full already defined.

**Highlight.** KW is the only document with yellow highlights. Key words show in yellow. Leave connective cues (`–`, `+`, `→`) and bold terms unhighlighted.

**Visuals.** Keep formulas, architecture and flow diagrams, and any visual a cue depends on. Drop duplicates and example screenshots. Cut the caption to a cue plus its source or timestamp.

## Worked example

Full:

> **2. Explain RL + components**
> Reinforcement Learning (RL) – ==task of learning== through ==trial and error==
> ==Goal-directed learning from interaction== – ==actions affect immediate + delayed rewards== – current actions shape ==future situations==
> 2 core components – **AE**
> 1. **==Agent==** – solution = ==computer program== – role = ==make decisions== to solve ==decision-making (DM) problems== under ==uncertainty==
> 2. **==Environment==** – representation of problem – ==E responds== with ==consequences== of actions = ==states, reward / cost==

KW:

> **RL + components**
> **RL** – ==task of learning – trial and error – goal-directed learning from interaction – actions affect immediate + delayed rewards – future situations==
> 2 components – **AE**
> 1. **==Agent==** – ==computer program – make decisions – DM problems – uncertainty==
> 2. **==Environment==** – ==E responds – consequences = states, reward / cost==

Mistakes this rule set prevents (all seen in older notes):
- A KW table with a row that Full does not have. That is a new fact.
- A KW mnemonic for a list whose items or order differ from Full.
- A mnemonic with fewer letters than the list has items.
- A cue chain like `May not – unique`, or a stray `– rival` that no longer says anything.
