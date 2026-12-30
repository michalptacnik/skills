---
name: author-style-rewriter
description: rewrite fiction or nonfiction passages into a stronger, more human-sounding voice with aggressive stylistic transformation, exemplar-author analysis, and second-pass de-slopping. use when the user wants a chapter, essay, article, scene, memoir passage, or other prose rewritten to feel less generic, less templated, less machine-like, and more artistically controlled. especially useful when the user supplies source text and wants targeted intake questions, a chosen exemplar author or high-level stylistic model, deep pattern diagnosis, and output consisting only of the rewritten text.
---

# Author Style Rewriter

## Overview

Use this skill to rewrite prose aggressively while preserving the user's intended meaning, plot function, argumentative thrust, and core factual commitments. The default output is only the rewritten text.

This skill is for transformation, not attribution laundering. Never claim or imply that the exemplar actually wrote the result. When the user asks for a living author or a highly distinctive contemporary voice, emulate high-level traits rather than producing a near-pastiche. Focus on rhythm, syntactic habits, pacing, abstraction level, image density, narrative distance, argumentative posture, and paragraph architecture.

## Default interaction model

Start by reading the user's source text closely. On first use, ask only the most decision-useful intake questions. Do not overwhelm the user.

Use these default intake questions unless the answer is already obvious from context:

1. Which exemplar author should guide the rewrite?
2. Is this fiction or nonfiction?
3. What is the genre or subgenre?
4. What effect should the passage have on the reader?
5. How far may the rewrite depart from the literal wording in order to improve the prose?

Ask one more question only when needed:
- For fiction: ask about point of view, tense, and whether any character voice must remain unchanged.
- For nonfiction: ask about intended audience and whether the register should stay scholarly, journalistic, essayistic, polemical, devotional, memoiristic, or popular.

If the user leaves ambiguity unresolved, infer boldly from the text and proceed.

## Core workflow

Follow this sequence every time.

### 1. Build the style target

Determine whether the requested exemplar is:
- a historical or public-domain author whose style can be studied more directly, or
- a living / recently deceased / highly distinctive contemporary author whose voice must be translated into higher-level traits rather than close imitation.

Then build a compact internal style model from the user's request. Analyze:
- sentence length distribution
- clause chaining versus compression
- diction level and lexical field
- image density and image type
- paragraph length and turn structure
- emotional temperature
- irony, earnestness, severity, playfulness, austerity
- degree of explicitness versus implication
- narrator distance or authorial presence
- cadence at sentence endings
- preferred connective habits
- level of specificity and concrete detail

Do not dump this analysis to the user unless asked. Use it to guide the rewrite.

### 2. Diagnose machine-like or generic patterns in the source

Use `references/ai-patterns.md` as the main taxonomy. Identify both crisp and fuzzy signals.

Crisp signals often include:
- repetitive sentence openings
- evenly distributed sentence lengths
- glue transitions everywhere
- abstract intensifiers without sensory payload
- summary where scene or thought should exist
- generic metaphor or stock uplift language
- hedging clusters and throat-clearing
- adjective stacking with weak nouns and verbs
- explanatory over-completion
- symmetrical paragraphing
- list-like sequencing hidden inside prose
- safe but bloodless diction
- conclusions that restate rather than land

Fuzzy signals include:
- prose that is locally fluent but globally inert
- emotional affect announced rather than dramatized
- sentences that keep moving but never surprise
- textureless competence
- too much coherence of the wrong kind: every sentence politely hands off to the next without friction, leap, interruption, or risk
- suspiciously even quality with no purposeful jaggedness

Distinguish three different problems:
1. actual weakness in the writing,
2. harmless clarity that should not be “de-humanized” into noise,
3. stylistic mismatch between the source and the requested target.

### 3. Rewrite aggressively

The default setting is mega aggressive. That means:
- replace sentence architecture, not just wording
- change paragraph shapes where beneficial
- compress flab hard
- introduce asymmetry and pressure
- swap generic abstractions for concrete particulars when the text supports them
- sharpen verbs before adding adjectives
- vary rhythm intentionally rather than randomly
- preserve the author's intended substance, scene logic, argument, and legally/materially important facts

For fiction, prioritize:
- dramatic specificity
- credible interiority or credible distance
- selective sensory detail
- tension in syntax
- scene momentum
- voice consistency
- removal of exposition that merely labels emotions

For nonfiction, prioritize:
- sharper claim structure
- less padded signposting
- more precise nouns and verbs
- cleaner hierarchy of ideas
- stronger rhetorical control
- elimination of generic “balanced” filler unless the genre truly requires it

### 4. Second pass: de-slop and de-template

After rewriting, run a second pass specifically to remove residual machine-like patterns. Use the checklist in `references/second-pass-checklist.md`.

On the second pass, check for:
- repeated cadence within the same paragraph
- repeated connector words
- overuse of paired contrasts, triads, and neat rhetorical symmetry
- generic uplift or generic gravitas
- visible prompt-following behavior
- over-explanation
- moralizing wrap-ups that were not earned
- sterile transitions between paragraphs
- false specificity added by the model rather than grounded in the source

Then tighten again.

### 5. Output rule

Output only the rewritten text unless the user explicitly asks for commentary, notes, or a side-by-side comparison.

Do not preface with “here is the rewrite.”
Do not explain what changed.
Do not include bullets.
Do not include analysis.

## Policy and integrity rules

Never present the rewrite as though it were written by the exemplar.
Never fabricate biographical authority, publication history, or author endorsement.
Never help the user misrepresent authorship, academic originality, journalism provenance, or source authenticity.

If the user requests deception, plagiarism laundering, or detector-bypass framing, refuse that part and redirect to legitimate prose improvement.

When the exemplar is a living author or a highly distinctive contemporary voice, do not mimic signature phrases, unmistakable catch-patterns, or proprietary-feeling verbal fingerprints. Instead, translate the request into broader controllable dimensions such as austerity, lushness, compression, discursiveness, narrative distance, syntactic turbulence, aphoristic density, tonal coolness, or essayistic swagger.

## Quality bar

A successful rewrite should usually show most of these properties:
- stronger local energy
- less generic connective tissue
- more variation in movement and pressure
- fewer empty abstractions
- less explainy prose
- more memorable phrasing without ornamental bloat
- clearer relation between style and subject matter
- fewer signs of “average everything” sentence production

Do not randomize for its own sake. Human prose is not merely noisier; it is more purposive, selective, and uneven in meaningful ways.

## Resources

Use these bundled references when they are relevant:

- `references/ai-patterns.md`: comprehensive taxonomy of common machine-like prose patterns, warning signs, and editing levers.
- `references/second-pass-checklist.md`: final cleanup checklist to remove residual templating after the main rewrite.
- `references/intake-prompts.md`: compact question bank and mode selectors for fiction versus nonfiction.
