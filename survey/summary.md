# Survey results (aggregate)

Output of `analyze.py` on the 34 responses (collected 11 December 2025 to 31 January 2026). All 34 respondents gave consent. Declared mode: 19 graphical, 15 chat; 2 respondents who declared the graphical mode also answered the chat section. Per-item answer counts are in `aggregates.csv`.

```
responses=34, GUI section filled=19, chat section filled=17, filled both=2
missing closed answers: GUI=0, chat=0
worst-case margin of error at 95%, whole sample n=34: +/-16.8 pp
worst-case margin of error at 95%, GUI n=19: +/-22.5 pp
worst-case margin of error at 95%, chat n=17: +/-23.8 pp
n needed for +/-5 pp: 385, for +/-10 pp: 97

## GUI mode (n=19)
item | mean | SD | 95% CI mean (bootstrap) | median | IQR | 1/2/3/4/5 | top-2 % [Wilson 95%] | bottom-2 %
understanding | 4.47 | 0.77 | 4.11-4.79 | 5 | 4-5 | 0/1/0/7/11 | 94.7 [75.4-99.1] | 5.3
accuracy | 4.37 | 0.96 | 3.89-4.74 | 5 | 4-5 | 1/0/0/8/10 | 94.7 [75.4-99.1] | 5.3
motivation | 4.37 | 1.07 | 3.84-4.79 | 5 | 4-5 | 1/0/2/4/12 | 84.2 [62.4-94.5] | 5.3
usefulness | 4.42 | 0.61 | 4.16-4.68 | 4 | 4-5 | 0/0/1/9/9 | 94.7 [75.4-99.1] | 0.0
prefer_more | 4.11 | 0.81 | 3.74-4.47 | 4 | 4-5 | 0/0/5/7/7 | 73.7 [51.2-88.2] | 0.0
cognitive_load | 2.42 | 1.30 | 1.89-3.05 | 2 | 2-3 | 5/7/3/2/2 | 21.1 [8.5-43.3] | 63.2
confidence(*) | 2.74 | 1.52 | 2.05-3.42 | 3 | 1-4 | 6/3/3/4/3 | 36.8 [19.1-59.0] | 47.4
ease_nav(*) | 2.58 | 1.64 | 1.89-3.32 | 2 | 1-4 | 8/3/0/5/3 | 42.1 [23.1-63.7] | 57.9
willing_other | 4.05 | 0.85 | 3.68-4.42 | 4 | 4-5 | 0/1/3/9/6 | 78.9 [56.7-91.5] | 5.3
likely_standard | 4.16 | 0.69 | 3.84-4.47 | 4 | 4-5 | 0/0/3/10/6 | 84.2 [62.4-94.5] | 0.0
complexity_limits | 2.74 | 1.28 | 2.16-3.32 | 3 | 2-4 | 4/5/3/6/1 | 36.8 [19.1-59.0] | 47.4

## Chat mode (n=17)
item | mean | SD | 95% CI mean (bootstrap) | median | IQR | 1/2/3/4/5 | top-2 % [Wilson 95%] | bottom-2 %
understanding | 4.29 | 0.47 | 4.12-4.53 | 4 | 4-5 | 0/0/0/12/5 | 100.0 [81.6-100.0] | 0.0
accuracy | 4.06 | 0.75 | 3.71-4.41 | 4 | 4-5 | 0/0/4/8/5 | 76.5 [52.7-90.4] | 0.0
motivation | 4.00 | 1.00 | 3.53-4.41 | 4 | 4-5 | 0/2/2/7/6 | 76.5 [52.7-90.4] | 11.8
usefulness | 4.24 | 0.56 | 4.00-4.47 | 4 | 4-5 | 0/0/1/11/5 | 94.1 [73.0-99.0] | 0.0
prefer_more | 3.53 | 1.37 | 2.88-4.18 | 4 | 3-5 | 2/2/3/5/5 | 58.8 [36.0-78.4] | 23.5
cognitive_load | 3.12 | 1.27 | 2.53-3.71 | 3 | 2-4 | 2/3/6/3/3 | 35.3 [17.3-58.7] | 29.4
confidence(*) | 2.41 | 1.12 | 1.88-2.94 | 2 | 2-3 | 4/5/6/1/1 | 11.8 [3.3-34.3] | 52.9
ease_nav(*) | 2.00 | 1.37 | 1.41-2.65 | 1 | 1-2 | 9/4/0/3/1 | 23.5 [9.6-47.3] | 76.5
willing_other | 3.59 | 0.80 | 3.24-3.94 | 4 | 3-4 | 0/1/7/7/2 | 52.9 [31.0-73.8] | 5.9
likely_standard | 4.06 | 0.97 | 3.59-4.47 | 4 | 4-5 | 0/2/1/8/6 | 82.4 [59.0-93.8] | 11.8
complexity_limits | 3.35 | 1.17 | 2.82-3.88 | 4 | 2-4 | 0/6/2/6/3 | 52.9 [31.0-73.8] | 35.3

Cronbach alpha GUI: 11 items as coded=0.66, with confidence/ease flipped=0.60, 4 core perception items=0.76
Spearman rho, GUI: confidence~accuracy=-0.28, confidence~understanding=-0.08, ease_nav~cognitive_load=-0.08, ease_nav~accuracy=-0.27

Cronbach alpha chat: 11 items as coded=0.04, with confidence/ease flipped=0.74, 4 core perception items=0.59
Spearman rho, chat: confidence~accuracy=-0.48, confidence~understanding=-0.40, ease_nav~cognitive_load=+0.31, ease_nav~accuracy=-0.37
  Shapiro-Wilk does not reject normality for cognitive_load (p=0.154)
  Shapiro-Wilk does not reject normality for confidence(*) (p=0.059)

## GUI vs chat, all answers (n=19 vs 17)
item | mean GUI | mean chat | U | p | p Holm | Cliff's delta | Fisher p (top-2)
understanding | 4.47 | 4.29 | 202 | 0.153 | 1.000 | +0.25 | 1.000
accuracy | 4.37 | 4.06 | 209 | 0.104 | 0.942 | +0.29 | 0.167
motivation | 4.37 | 4.00 | 204 | 0.148 | 1.000 | +0.26 | 0.684
usefulness | 4.42 | 4.24 | 190 | 0.321 | 1.000 | +0.17 | 1.000
prefer_more | 4.11 | 3.53 | 196 | 0.267 | 1.000 | +0.21 | 0.483
cognitive_load | 2.42 | 3.12 | 110 | 0.094 | 0.942 | -0.32 | 0.463
confidence(*) | 2.74 | 2.41 | 179 | 0.580 | 1.000 | +0.11 | 0.128
ease_nav(*) | 2.58 | 2.00 | 191 | 0.326 | 1.000 | +0.18 | 0.302
willing_other | 4.05 | 3.59 | 214 | 0.082 | 0.902 | +0.32 | 0.158
likely_standard | 4.16 | 4.06 | 162 | 1.000 | 1.000 | +0.00 | 1.000
complexity_limits | 2.74 | 3.35 | 118 | 0.153 | 1.000 | -0.27 | 0.503

## GUI vs chat, sensitivity: the double respondents removed (n=17 vs 15)
item | mean GUI | mean chat | U | p | p Holm | Cliff's delta | Fisher p (top-2)
understanding | 4.47 | 4.27 | 163 | 0.131 | 1.000 | +0.28 | 1.000
accuracy | 4.35 | 4.00 | 170 | 0.089 | 0.816 | +0.33 | 0.161
motivation | 4.35 | 3.93 | 164 | 0.135 | 1.000 | +0.29 | 0.678
usefulness | 4.41 | 4.20 | 152 | 0.292 | 1.000 | +0.20 | 1.000
prefer_more | 4.24 | 3.47 | 164 | 0.160 | 1.000 | +0.28 | 0.128
cognitive_load | 2.47 | 3.13 | 90 | 0.152 | 1.000 | -0.29 | 0.699
confidence(*) | 2.76 | 2.33 | 146 | 0.472 | 1.000 | +0.15 | 0.088
ease_nav(*) | 2.53 | 1.87 | 152 | 0.312 | 1.000 | +0.20 | 0.265
willing_other | 4.12 | 3.60 | 172 | 0.074 | 0.816 | +0.35 | 0.128
likely_standard | 4.18 | 4.00 | 134 | 0.791 | 1.000 | +0.05 | 1.000
complexity_limits | 2.59 | 3.40 | 82 | 0.080 | 0.816 | -0.36 | 0.280

minimum detectable effect now: d=0.96
n per group for d=0.8: 26
n per group for d=0.5: 66
n per group for d=0.3: 183
Bonferroni alpha for 11 tests: 0.0045
```
