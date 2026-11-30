# Background

[README](../README.md) · Next: [Decisions →](01_decisions.md)

> **Key:** **A1** Status quo · **A2** Constitutional amendment: 55% threshold for local special taxes ·
> **A3** Proportional reassessment of company-owned property · **A4** Housing growth allocation.

## The assignment

PPD 554 Group Policy Analysis Project: a full policy analysis for a client, with an issue diagnosis, policy
alternatives, four criteria, a projection of outcomes against those criteria, the key tradeoff and a
recommendation.

**Client:** Senator Jerry McNerney, Chair of the California Senate Revenue and Taxation Committee, which reviews
legislation on state and local taxes, including property tax rules and city-specific sales taxes.

## The problem

California's largest cities are projecting budget deficits: city revenue is not keeping up with the cost of
services (City of Long Beach, 2026; Brennan, 2026). Proposition 13 (1978) capped the property tax rate at 1% and
limited assessment growth. Later measures (Propositions 4, 62, 218 and 26), ERAF and the end of redevelopment
narrowed local revenue further. Struggling cities turn to the state, whose own budget faces deficits of more than
$15 billion a year from 2028-29 (LAO, 2026). In 2025 Los Angeles sought state help for a gap of nearly $1 billion
and was refused (Insurance Journal, 2025; Washington Examiner, 2025).

Reform has repeatedly stalled: Proposition 15 (2020) failed 48% to 52%, Proposition 5 (2024) failed 45% to 55%,
and entity-reassessment bills (SB 17, AB 2372, and SB 259 of 2016) died in the Legislature. (A later SB 259 on an
unrelated topic did pass; it is not the bill cited here.)

## The alternatives being tested

| Code | Alternative | Approval path |
|---|---|---|
| **A1** | Status quo: cities keep closing gaps through layoffs and service cuts | None |
| **A2** | Constitutional amendment lowering the voter threshold for local special taxes from two-thirds to 55% | Two-thirds of each house, then a majority of voters |
| **A3** | Proportional reassessment of company-owned property (amend Rev. & Tax. Code § 64): when X% of a company's ownership changes hands, X% of its property is reassessed | Two-thirds of each house and the Governor |
| **A4** | Housing growth allocation (new section modeled on § 97.70): cities receive an extra 0.1% of each new home's assessed value for 10 years, through the channel the 2004 VLF swap already uses (county auditor-controllers). Counties and special districts fund all of it out of the new home's 1%, in proportion to their shares (14.1% and 20.2% of the levy); schools (ERAF) are untouched and the state pays nothing | Majority of each house and the Governor |

**Recommendation (memo):** prioritize A4 as a near-term step, while building support for A3 as the longer-term
reform. TODO: confirm with the group.

## The criteria, and what the model provides for each

| Criterion | What the model provides |
|---|---|
| **Effectiveness** | New annual local revenue (A2 and A4 forecast from public data; A3 shown as a what-if at documented estimates); and **stability**: measured year-to-year volatility of each city revenue source (property vs. sales vs. other taxes) |
| **Political feasibility** | The approval path per alternative (a table). Opposition ratings stay in the memo |
| **Equity** | Taxpayer equity: the gap between new and long-held commercial property (A3; reported from LAO, not modeled). Government equity: each city's share of A4's allocation, from HCD completions |
| **Cost** | Change in state General Fund spending per alternative, under each Prop 98 test, against the $15B+ deficit |
| **Cost: self-funded** | Self-funded = no rise in state General Fund spending, checked under each Prop 98 test (`outputs/tables/self_funding.csv`). All three alternatives are. A4 also reports what counties and special districts give up, as the cost side of government equity |
