# What is outdated in `Team18_Abyss_RetrofitIQ.pdf`

The PDF is one page and has not been edited. Figures below are modelled results from the app on 17 December 2026.

| Section of the page | Says | Should say |
| --- | --- | --- |
| Work progress | "All six modules read one shared scenario result"; six boxes | Keep, and add the City map: run any of 167 derived drain catchments, open a neighbourhood in 3D, see the knock-on to neighbouring areas |
| Work progress, "drains to roads to critical facilities" | rainfall, heat or wind | Also air quality, and power |
| "What it shows" heading | 20 mm, INR 60 lakh budget | 30 mm in one hour, INR 5 crore budget. (At 20 mm and INR 60 lakh nothing affordable now helps: loss stays 6.) |
| First tile | 6 → 0 service loss | 14 → 8 |
| Second tile | 1 → 0 facilities lost | 2 → 1 (road segments disrupted 4 → 2) |
| Third tile | INR 40 lakh, illustrative | INR 2.35 crore (range 0.86 to 2.48 crore), screening estimate |
| Fourth tile | INR 56 lakh → 0, "fix highest risk first" | INR 4.9 crore leaves loss at 12 (from 14) |
| Network screenshot | Old diagrams | `docs/images/3d-view.png` or `docs/images/cascade-stages.png` |
| Strategy table screenshot | Old costs and results | `docs/images/ranked-retrofits.png` or `docs/images/portfolios.png`. Figures: best (D6) 2.35 crore 14 → 8; highest risk first 4.9 crore 14 → 12; cheapest first 4.33 crore 14 → 14 |
| Current status, tests | 134 backend, 344 engine and data, 21 frontend, 2 browser | 181 backend, 453 engine and data, 42 frontend, 7 browser |
| Current status, merge | "All six modules merged into our main branch" | True for the six modules. The 3D city view and knock-on are merged only once the final pull request is |
| Current status, next | surveyed capacities, validation, live copilot trial | Unchanged; add deployment |
| Challenges | "No public data on drain capacity..." | Unchanged; still true |
| Footer | "Merged work: Pull request #5" | Pull requests #5 to #12, plus the final one |

New things worth a line if there is space: nature-based measures compared with grey ones, equity weighting, cost ranges from cited sources.
