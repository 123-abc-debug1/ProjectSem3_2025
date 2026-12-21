# Sprint backlog

Sprint goal: investigate the relationship between soil moisture, ambient temperature and relative humidity, and compare linear regression and LSTM forecasts on the same chronological holdout.

| ID | User story | Acceptance criteria | Planned days |
|---|---|---|---|
| US1 | As a reviewer, I want a reproducible repository and Sprint plan so I can track the work. | README, backlog, Excel burndown, and genuine Git milestones. | 1 |
| US2 | As an analyst, I want periodic sensor observations to study drying without watering. | At least two days of half-hourly soil moisture, temperature and relative humidity. Document hardware or explicitly identify the substitute data source. Validate timestamps and value ranges. | 1–4 |
| US3 | As an analyst, I want cleaned observations so plots and predictions use consistent inputs. | Document cleaning, noise reduction and normalization. Include descriptive statistics and plots. | 5–7 |
| US4 | As a reviewer, I want a baseline and a sequence model so I can compare predictions. | Train linear regression and LSTM using time-ordered splits and compare errors on the same holdout period. | 8–11 |
| US5 | As an assessor, I want evidence and a walkthrough so I can reproduce and evaluate the work. | Public-facing submission materials as specified in the assignment, including an English PDF and a Bilibili walkthrough under 10 minutes. | 12–14 |

The day numbers describe the Sprint plan. Record actual hours and Git commits as the work occurs. Day 1 produced a synthetic fallback dataset and validation evidence. Physical collection, preprocessing, and models are pending.
