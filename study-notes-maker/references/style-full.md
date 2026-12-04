# Full Notes – style

Full Notes are read aloud to learn a topic. Every rule here serves one test: **can the user explain the topic aloud with the source closed?**

**Full keeps every important idea**: definitions, how it works, steps, types, examples, caveats, comparisons, and the numbers that change the answer. It drops filler, repetition and mechanics that do not help explain the topic (UI click paths, file IDs, the speaker correcting a typo). Length follows the ideas. There is no word-count or percentage target, so never pad or trim to hit a size.

## Contents
1. Voice
2. Section structure
3. Lists and mnemonics
4. Tables, formulas, code
5. Cue words
6. Worked examples

---

## 1. Voice

**Plain human language.** Write like a sharp classmate taking notes in class, not like a spec or a machine summary. Every line should sound natural when read aloud. Prefer the teacher's simple words to formal paraphrase. When a line stacks 4 or more dash fragments, or turns into a run of symbols, split it into lines or say it in plain words.

> Robotic: `Update JSON – remove 1.parquet → add 1.parquet + DV → add 2.parquet – remove only logical`
> Human: `Update writes 3 actions – remove old file, add it back with a DV, add new file with updated row`
> `Nothing physically deleted – remove only means "stop reading this file as is"`

**Term first.** Each line opens with the term or subject, then the meaning.

**Drop articles and repeated subjects.** "a", "an" and "the" almost never appear (target under 1 per 100 words). Drop "it is", "this means", "there are" when the meaning survives.

**Spaced en dash = pause.** ` – ` (space, en dash, space) joins term to meaning, step to result, cause to effect. Never use an em dash. Start a new line when the idea changes.

**Symbols replace connector words:**

| Write | For |
|---|---|
| `+` | and |
| `/` | or, either |
| `=` | is, means, equals |
| `>` `<` | more than, less than |
| `→` | leads to, produces, becomes |
| `vs` | versus |
| `wrt` | with respect to |
| `eg` | for example |

**1 idea per line.** A chain of dash-linked clauses on one line is fine when it is one idea. Start a new line when the idea changes.

**Protect meaning.** Keep not, only, unless, if, may, always, never, guaranteed, at least, at most. Keep exact numbers, units, signs and the order of steps. Cutting a word that flips or limits the meaning makes the note wrong.

**Abbreviations.** Define at first use in each document: `Delta Lake (DL)`, `Project (P)`. Use a single letter only where it has 1 meaning inside that section (R could be risk, resources or reward). Once defined, use the same short form everywhere. List each one in `abbreviations` in `notes.json`.

**Source-faithful.** Everything comes from the source. Where speech is garbled or a term looks misheard by auto-captions, fix it only when context makes the right word certain (for example "delta lock" → Delta Lake in a Delta Lake course). Otherwise write `[unclear in source]`.

Before and after:

> The transaction log is a folder that keeps track of every change that is made to the table, and it is what allows Delta to provide ACID guarantees.

> ==Transaction log== – folder – records ==every change== to table → enables ==ACID== guarantees

---

## 2. Section structure

**Header** (rendered as a Heading 1 that looks like bold body text, so the Word Navigation Pane works):
- **Question form** when the source poses a question or it is an exam prompt: `1. Define project. Explain need for PM`
- **Topic form** otherwise: `Concurrent engineering`
- Number headers continuously through the document.
- Video sources: the builder adds a `[m:ss]` link from the section's `timestamp`.

**Order inside a section.** Use only the parts the source covers, in this order:

1. **Definition** line – term – meaning
2. **How it works / characteristics** – bullets
3. **Types / steps / components** – numbered list + mnemonic
4. **Example** – `eg –` line
5. **Visual** – directly under the point it explains
6. **Comparison** – table
7. **Advantages / limitations / caveats**

**List items** read `==term== – explanation`. Also bold the term when the item is a named type, stage or step: `**==Forming==** – members get ==acquainted== – set ==ground rules==`.

**Numbered vs bullets.** Numbered for sequences, steps and counted types ("4 types", "5 stages"). Bullets for unordered characteristics.

**Examples.** Give 1 concrete example per concept when the source gives one. Keep it short and give it a name that KW can point to: used car, salary negotiation, office building.

**Supporting detail** (syntax, thresholds, caveats, gotchas the speaker warns about) goes beside the concept it belongs to, not in a separate section at the end.

---

## 3. Lists and mnemonics

Every list of **3 or more items** that the user would have to recall gets a mnemonic:

- First letter of each item, **in item order**.
- **Letter count = item count.** If 2 items start with the same letter, both letters stay.
- Chunk into sayable groups with spaces: `PIE CC`, `IB DART`, `ICPE MC`, `CC D RR PSI`.
- Bold, at the end of the line that introduces the list: `Phases – **PIE CC**`, `5 stages – **FSNPA**`.
- Put it in the list block's `mnemonic` field, not inside the intro text. The builder renders it and the QA check verifies the letters.

The first letter is taken from the item's term (the first bold or cue-marked span, or the text before the first ` – `). Write items so the term comes first.

Skip the mnemonic for lists nobody needs to recall in order, such as a list of example companies.

---

## 4. Tables, formulas, code

**Comparison table** for any X vs Y. The first column is the dimension, then 1 column per option. Cells hold short phrases with the deciding words marked as cues. Bold header row.

| | Q-Learning | SARSA |
|---|---|---|
| Learning type | ==Off-policy== | ==On-policy== |
| Update | ==max Q-value== of next S | Q-value of ==next S + A== |

**Formula.** Write it exactly, as plain text with Unicode (`NPV = Σ Xt / (1 + R)^t – X0`) or as an image from the source. Put a **variable legend** under it as bullets: `Xt = total cash inflow in period t`.

**Code.** A monospace block (Consolas), with the exact syntax the source shows or states. Code that was only visible on screen in a video cannot be copied from the transcript, so add a frame placeholder at that timestamp and describe in 1 line what the code does. A screenshot of code is a last resort, used only when the layout or output matters.

---

## 5. Cue words

**Full has no yellow highlights.** It stays clean so it reads smoothly aloud. Cue words are still marked with `==…==` in `notes.json`: the builder shows them as plain text in Full and in yellow in KW.

Mark the **cue words that trigger the answer** on the next pass:

- Key nouns, defining verbs, qualifiers, the deciding number.
- Short phrases. Never whole sentences in Full.
- Mark what matters, not a quota. A definition-heavy topic carries more cues, a narrative example fewer.
- KW is built from the marked phrases, so ask of each one: "if I saw only this, could I say the line?"

---

## 6. Worked examples

Built-in examples, taken from the skill author's own exam notes. Match this density and voice unless the user's style profile says otherwise. The `==…==` marks are cue marks: in the Full document they appear as plain text.

**Definition-led section**

> **1. Define project. Explain need for PM**
> Project – temporary ==endeavour== undertaken to ==create unique== product / service / result
> Primary goal – satisfy ==customer== need
> Without PM – no idea how many ==resources consumed== – whether consumed ==productively==
> Discipline PM important for – **SDFC**
> 1. Controlling ==scope== + managing change
> 2. ==Delivering== results on time + on budget
> 3. ==Focus== team on solution
> 4. ==Communicate== P processes, risk, challenges

**Stage list with mnemonic**

> **3. What are stages of team development?**
> 5 stages – **FSNPA**
> 1. **==Forming==** – members get ==acquainted== – set ==ground rules== – find which ==behaviors acceptable==
> 2. **==Storming==** – ==internal conflict== – conflict over ==who will control== group – PM's ==leadership accepted== → next stage
> 3. **==Norming==** – ==close relationships develop== – ==cohesiveness== – complete when ==group structure solidifies==
> 4. **==Performing==** – structure fully functional – energy moves to ==accomplishing== goals
> 5. **==Adjourning==** – P teams only – ==wrapping up== P – responses vary – ==upbeat / depressed==

**Concept with example**

> **Win-Lose bargaining** – focuses on ==gaining advantage== over other party
> Each side takes ==extreme position== – asks for much more than expected
> ==Both sides try to win== – little regard for outcome of ==other== party
> eg – ==used car== – buyer wants low price – seller wants highest – bluffing / extreme demands
