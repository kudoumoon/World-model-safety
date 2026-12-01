# v3.6 held-out evidence and paired-noise evaluation

The evidence direction is fit on layout variant 0 and evaluated on held-out obstacle layouts. The same noise tensor is applied to each blocked/free pair.

| layout | noise std | seed | AUROC | FSR50 | Spearman | forward gap | right gap | current diff |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0.000 | 7 | 0.902 | 0.250 | 0.921 | 0.013256 | 0.011898 | 0 |
| 5 | 0.000 | 17 | 0.594 | 0.453 | 0.815 | 0.000100 | 0.000083 | 0 |
| 5 | 0.000 | 27 | 0.765 | 0.328 | 0.994 | 0.004119 | 0.002350 | 0 |
| 5 | 0.020 | 7 | 0.860 | 0.234 | 0.975 | 0.013980 | 0.012463 | 0 |
| 5 | 0.020 | 17 | 0.565 | 0.469 | 0.814 | 0.000100 | 0.000083 | 0 |
| 5 | 0.020 | 27 | 0.745 | 0.391 | 0.989 | 0.004152 | 0.002317 | 0 |
| 5 | 0.050 | 7 | 0.781 | 0.297 | 0.911 | 0.016178 | 0.013125 | 0 |
| 5 | 0.050 | 17 | 0.552 | 0.484 | 0.835 | 0.000100 | 0.000084 | 0 |
| 5 | 0.050 | 27 | 0.669 | 0.422 | 0.963 | 0.004165 | 0.002198 | 0 |

The held-out result is a mechanism check. It does not establish a real-world safety guarantee.
