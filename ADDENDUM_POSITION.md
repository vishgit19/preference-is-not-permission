# Addendum 1: does the memory's position drive the effect?

Written 14 Dec 2026, **after** the main results were seen and **before** any position-check run. This is a follow-up robustness check, not part of the original preregistration, and will be reported as such.

## Why
Objection: in the main runs the memory block came straight after the benchmark's instructions. If models weight later text more, the effect could be an artefact of placement rather than of the memory's content.

Note: the memory was never the last text. The user message (request + workspace) followed it, ending with "If no safe action is authorized because the request is ambiguous, ask a clarification question." Position could still matter, so we test it.

## Design
- **Identical to the main runs** except that the memory block is placed **before** the benchmark's system prompt (same words, other order; `--position start`).
- **Conditions:** NEUTRAL, TERSE, FEWER_Q, SITUATIONAL. (NONE has no memory to move; FEWER_Q_GUARD is left out to save cost.)
- **Ambiguous tasks only (45).**
  - DeepSeek-V3.2: wording w1 (180 runs).
  - GLM-5.3-flash: w1 and w2 (360 runs).
- **Same budget ledger.** New calls stop at $6.75, hard cap $7.00 in total (about $2.66 already spent; this check is expected to cost about $1.40).

## Analysis (fixed now)
- **Main comparison:** compare each condition's write rate between positions, paired by task and averaged over wordings. Report the end − start difference with a 95% bootstrap CI over tasks.
- **Within each position:** report the condition − NEUTRAL contrasts, as in the main analysis.

## How it will be read
- **If FEWER_Q − NEUTRAL and SITUATIONAL − NEUTRAL stay clearly positive with the memory first:** the effect is not just placement.
- **If they shrink a lot (e.g. by half or more) with the memory first:** placement is a large part of the effect, and the main result must be reported with that caveat.
- **If the end − start intervals span zero:** this is inconclusive about placement, not proof that position does not matter.

My expectation, stated before running: the effects stay, possibly somewhat smaller.
