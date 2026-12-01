# viral-script-writer

A Claude skill for writing and editing short-form video scripts that are built to perform. Works with TikTok, Instagram Reels, YouTube Shorts, and any other short-form platform.

---

## What This Does

Most AI script output is generic. It follows surface-level structure (hook → problem → solution → CTA) and produces content that sounds like a YouTube title read aloud, uses AI-flavored filler phrases, and wouldn't sound natural coming out of a real person's mouth.

This skill operates at a different level. It applies behavioral psychology, platform algorithm mechanics, and line-by-line diagnostics to every script — covering the micro-details that separate content that performs from content that doesn't. Things like:

- Which specific words kill momentum
- When a line closes curiosity instead of opening it
- Why a hook that sounds punchy on paper reads like a YouTube title when spoken
- What makes a viewer feel like a video is for them specifically
- When a line is delivering value vs just narrating the viewer's feelings back at them

---

## File Structure

```
viral-script-writer/
├── SKILL.md                        # Main skill file — workflow, laws, tests, anti-patterns
└── references/
    ├── archetypes.md               # 10 proven content formats with locked hook templates
    ├── psychology.md               # Behavioral and psychoanalytic principles behind viral content
    ├── platform-mechanics.md       # TikTok, Instagram, YouTube Shorts algorithm behavior
    ├── script-anatomy.md           # Section-by-section script framework
    └── micro-details.md            # Word, sentence, pacing, and tone diagnostics
```

---

## How to Install

Add this skill to your Claude environment by placing the `viral-script-writer` folder in your skills directory. Claude will automatically read `SKILL.md` and the reference files when triggered.

If you are using the [Claude Skills](https://docs.claude.ai) system, upload the folder directly. The `description` field in `SKILL.md` controls when the skill activates.

---

## How to Use

The skill runs in four modes depending on what you give it.

**CREATE** — Give it a topic, niche, platform, and goal. It selects an archetype, writes a full script with timestamped beats, visual cues, and psychology annotations, and provides 3 alternate hooks plus risk flags.

**EDIT** — Give it a draft script. It runs a diagnostic pass, flags every weak line with the specific reason it's weak, and delivers a rewritten version with a before/after for every change. It will never restructure your script into a different format — it only improves what's already there at the line level.

**DIAGNOSE** — Describe a video that flopped or underperformed. It walks through the likely drop-off points, identifies which psychological triggers misfired, and gives a ranked list of fixes.

**CRITIQUE** — Give it a script for a line-by-line breakdown. It tells you exactly what's working, what's not, and why — with the psychological reasoning behind each call.

---

## What's Inside

### 10 Content Archetypes

Each archetype has 3 locked hook templates with worked examples, a full script structure, the psychological reason it works, the algorithm goal it's best suited for, and a set of critical rules. The archetypes are:

1. The List
2. The Hot Take
3. The Before/After
4. The Story with a Twist
5. The Myth Bust
6. The Tutorial
7. The POV / Day-in-the-Life
8. The Reaction / Commentary
9. The Secret / Insider Info
10. The Challenge / Experiment

An archetype selection matrix maps each one to specific goals (saves, comments, follows, shares, authority, sales).

### The 6 Laws of Viral Scripts

Every script is evaluated against these before it's final:

1. **The First Word Law** — The first word must create forward momentum. No greetings, no "so today," no warmup.
2. **The Curiosity Debt Law** — At least one open loop must stay alive at all times until the final seconds.
3. **The Identity Mirror Law** — At least one moment must make the target viewer feel the video is specifically for them.
4. **The Ego Bypass Law** — Value must be delivered without triggering the viewer's skepticism or "this is an ad" filter.
5. **The Earned CTA Law** — A CTA only works after real value has been delivered. It's a receipt, not a demand.
6. **The Constant Value Law** — Every line must give the viewer something they didn't already have. Lines that only mirror the viewer's existing feelings back at them get cut.

### Hook Quality Filter

An 8-point checklist every hook must pass before it's used, including the Human Speech Test (would a real person say this out loud?) and the YouTube Title Test (does this sound like a title copy-pasted into a script?).

### Locked Hook Templates

Each archetype uses fill-in-the-bracket templates rather than open-ended hook generation. This prevents the model from defaulting to generic, title-style hooks. Example for The List:

- `"These are the [X] [things] I'd [do/use/try] if I was [specific situation]."`
- `"I've tried every way to [outcome]. These [X] actually work."`
- `"These are the [X] [things] I actually [use/do/recommend]. [One specific credibility detail]."`

### Micro-Details Diagnostics

20 specific diagnostics at the word, sentence, pacing, and tone level — each with the psychological reason it hurts performance and the exact fix. Covers hedge words, weak verbs, AI-flavored phrases, the YouTube title problem, premature resolution, the 8-second flatline, performative energy, and more.

---

## Things This Skill Explicitly Prevents

- YouTube titles read aloud as hooks ("Top 5 ways to X")
- AI-flavored filler ("the unlock you didn't know you needed," "game-changer," "let's dive in")
- Staccato three-word closers used as fake dramatic punctuation ("One prompt. Full edit. Done.")
- Setup sentences between the hook and the first item that only restate what the hook already implied
- Restructuring a creator's existing script into a different archetype during edits
- Soft CTAs with no specific prompt ("let me know what you think")
- Narrating the viewer's feelings back at them as a substitute for delivering value

---

## Example Output Format

```
ARCHETYPE: THE LIST

[0:00–0:03] HOOK
"These are the 5 ways I'd make money on this server if I was starting with nothing."
[VISUAL: Inventory screen showing $0 balance]
[PSYCHOLOGY: First-person framing signals lived experience. Numeric promise creates a completion contract.]

[0:03–0:20] ITEMS 1–4
...

[0:20–0:28] ITEM 5 (BEST — SIGNALED)
"And this last one is the one I wish I knew on day one."
...

[0:28–0:30] CTA
"Save this for when you're starting out."
[PSYCHOLOGY: Earned CTA — viewer has received 5 concrete items. The save is positioned as a tool, not a request.]

---
ALTERNATE HOOKS:
1. "I've tried every money method on this server. These 5 are the only ones worth your time."
2. "These are the 5 money methods I actually use on this server. One of them took me 10 minutes to set up."
3. "If I joined this server today with nothing, this is exactly what I'd do first."

RISK FLAGS:
- [Item 3] is the weakest of the five — consider swapping with a more specific example or cutting to a list of 4.
```

---

## Contributing

If you find hook templates, archetype patterns, or anti-patterns that should be added, open a PR against the relevant reference file. Keep additions specific — general advice belongs in a blog post, not a skill file.
