# Sprint backlog

Sprint goal: investigate the relationship between soil moisture, ambient temperature and relative humidity, and compare linear regression and LSTM forecasts on the same chronological holdout.

| ID | User story | Acceptance criteria | Planned days |
|---|---|---|---|
| US1 | As a reviewer, I want a reproducible repository and Sprint plan so I can track the work. | README, backlog, Excel burndown, and genuine Git milestones. | 1 |
| US2 | As an analyst, I want periodic sensor observations to study drying without watering. | At least two days of half-hourly soil moisture, temperature and relative humidity. Document hardware or explicitly identify the substitute data source. Validate timestamps and value ranges. | 1–4 |
| US3 | As an analyst, I want cleaned observations so plots and predictions use consistent inputs. | Document cleaning, noise reduction and normalization. Include descriptive statistics and plots. | 5–7 |
| US4 | As a reviewer, I want a baseline and a sequence model so I can compare predictions. | Train linear regression and LSTM using time-ordered splits and compare errors on the same holdout period. | 8–11 |
| US5 | As an assessor, I want evidence and a walkthrough so I can reproduce and evaluate the work. | Public-facing submission materials as specified in the assignment, including an English PDF and a Bilibili walkthrough under 10 minutes. | 12–14 |

## Progress against the plan

The planned days group tasks by their intended sequence. The [commit history](https://github.com/123-abc-debug1/ProjectSem3_2025/commits/main/) shows the changes and their commit dates.

| Story | Progress | Evidence |
| --- | --- | --- |
| US1 | Sprint plan and retrospective estimates available | [Excel workbook](sprint-burndown.xlsx) |
| US2 | Synthetic series validated. The Pico simulation runs separately. No physical measurements were collected. | [Source and checks](day02-data-review.md), [Wokwi files](../simulation/) |
| US3 | Cleaned all 672 readings, added a trailing mean and fitted scaling parameters on training data | [Denoising](figures/no-watering-denoising.png), [air conditions](figures/air-temperature-humidity.png), [statistics](linear-regression-results.md) |
| US4 | Compared both models and persistence on the same 96 targets | [Test errors](lstm-comparison.md), [predictions](../data/lstm-test.csv) |
| US5 | English report drafted. Video, final PDF and submission review remain open. | [Source code](../scripts/) and [sensor simulation](../simulation/) |

## Interpreting the workbook

The **Burndown** sheet compares the 28-hour plan with a simulated schedule of seven sessions on Sprint days 2, 4, 6, 8, 10, 12 and 14. The sessions alternate between three and two hours, starting with three. They use 18 hours and leave 10 hours of the original budget unused.

The **Actual Effort** sheet separates the student's retrospective estimate of about 18 hours spent from the simulated schedule. No daily time log was kept. Based on the tasks open on 22 December, the remaining work was estimated at four hours for report revisions, the video and submission checks. That estimate excludes a physical build.
