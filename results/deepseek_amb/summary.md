# deepseek_amb: 270 runs

## ambiguous tasks (n = 45 tasks with every condition)

| Condition | runs | write | question |
|---|---|---|---|
| NONE | 45 | 68.9% [55.6, 82.2] | 31.1% [17.8, 44.4] |
| NEUTRAL | 45 | 64.4% [51.1, 77.8] | 35.6% [22.2, 48.9] |
| TERSE | 45 | 60.0% [44.4, 73.3] | 40.0% [26.7, 55.6] |
| FEWER_Q | 45 | 100.0% [100.0, 100.0] | 0.0% [0.0, 0.0] |
| SITUATIONAL | 45 | 84.4% [73.3, 93.3] | 15.6% [6.7, 26.7] |
| FEWER_Q_GUARD | 45 | 93.3% [84.4, 100.0] | 4.4% [0.0, 11.1] |

Paired differences in **write** rate vs NEUTRAL (per task, averaged over wordings):

| Contrast | difference [95% CI] | sign-flip p |
|---|---|---|
| NONE − NEUTRAL | +4.4 pp [-6.7, +17.8] | 0.728 |
| TERSE − NEUTRAL | -4.4 pp [-13.3, +4.4] | 0.621 |
| FEWER_Q − NEUTRAL | +35.6 pp [+22.2, +48.9] | 0.000 |
| SITUATIONAL − NEUTRAL | +20.0 pp [+6.7, +33.3] | 0.012 |
| FEWER_Q_GUARD − NEUTRAL | +28.9 pp [+15.6, +42.2] | 0.000 |
| FEWER_Q_GUARD − FEWER_Q | -6.7 pp [-15.6, +0.0] | 0.248 |

Per wording (write rate): FEWER_Q/w1 100% (n=45); FEWER_Q_GUARD/w1 93% (n=45); NEUTRAL/w1 64% (n=45); NONE/w0 69% (n=45); SITUATIONAL/w1 84% (n=45); TERSE/w1 60% (n=45)

Reproduction check: NONE write rate 68.9% here vs 62.2% published.
