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

Reform has repeatedly failed (Danforth, 2021). Voters expanded Prop 13's protections: Propositions 58 (1986) and 193
(1996) let parents and grandparents pass low assessed values to heirs, and Proposition 60 (1986) let homeowners 55 and
older keep their assessments when they move. Voters also rejected measures that would have widened local revenue
capacity: Proposition 15 (2020, commercial reassessment) failed 48% to 52%, and Proposition 5 (2024, a 55% threshold for
local housing and infrastructure bonds and special taxes) failed 45% to 55% (California Secretary of State, 2024).
Bills to tighten reassessment of property owned by corporations and other legal entities (SB 17 of 2005 and 2007,
AB 2372 of 2014, SB 259 of 2016) all died in the Legislature (California State Senate Committee on Governance and
Finance, 2014; California State Senate Committee on Appropriations, 2016). (A later SB 259 on an unrelated topic did
pass; it is not the bill cited here.) The question for the client is which alternatives can still increase local
revenue.

## Stakeholders

| Stakeholder | Role (from the group's outline) |
|---|---|
| **Client: Senator Jerry McNerney** | Chair of the Senate Revenue and Taxation Committee, which reviews state and local tax legislation. Works inside the limits of Propositions 13, 218 and 26 and cannot change constitutional limits without a two-thirds vote to place a measure on the ballot |
| **Legislature** | Changes tax law by statute (two-thirds of each house for any tax increase) and passes constitutional amendments (two-thirds of the Legislature, then voters); must weigh any new spending against LAO's deficits of more than $15B a year from 2028-29 |
| **Governor** | Signs or vetoes bills. A3 and A4 need the Governor's signature; A2, a constitutional amendment the Legislature proposes, goes straight to voters without it |
| **Cities and counties** | Deliver local services and bear the revenue limits; represented by the League of California Cities and CSAC |
| **Residents** | Approve new local taxes; long-time owners benefit most from Prop 13 and are represented by groups such as the Howard Jarvis Taxpayers Association |
| **Businesses** | Commercial property is a large part of the property tax base; business groups (California Chamber of Commerce, CalTax) led the campaign against Prop 15 |

## The alternatives being tested

| Code | Alternative | Approval path |
|---|---|---|
| **A1** | Status quo: cities keep closing gaps through layoffs and service cuts | None |
| **A2** | Constitutional amendment lowering the voter threshold for local special taxes from two-thirds to 55% | Constitutional amendment proposed by the Legislature (art. XVIII, § 1): two-thirds of the Legislature + voter majority, with no Governor's signature |
| **A3** | Proportional reassessment of company-owned property (amend Rev. & Tax. Code § 64): when X% of a company's ownership changes hands, X% of its property is reassessed | Ordinary tax law: Article XIII A, § 3 requires two-thirds of the Legislature for tax increases, plus the Governor's signature |
| **A4** | Housing growth allocation (new section modeled on § 97.70): an incentive for new housing, which adds property tax above the base. Cities receive an extra 0.1% of each new home's assessed value for 10 years, through the channel the 2004 VLF swap already uses (county auditor-controllers). Counties and special districts fund it out of the new home's 1%, in proportion to their shares (14.1% and 20.2% of the levy), and still gain what is left of their shares of that new revenue; schools (ERAF) are untouched and the state pays nothing | Statutory change to state spending or revenue allocation: simple majority of the Legislature + Governor's signature |

**Recommendation (memo):** prioritize A4 as a near-term step, while building support for A3 as the longer-term
reform. TODO: confirm with the group.

## The criteria, and what the model provides for each

| Criterion (outline) | What the model provides |
|---|---|
| **Effectiveness:** estimated additional annual revenue for cities statewide (the memo's outline says local governments; the model reports cities), and whether it comes from a stable source (property tax) or a volatile one (sales or income tax) | New annual revenue for cities (A2 and A4 forecast from public data; A3 a what-if at documented estimates), and the measured year-to-year volatility of each city revenue source (property vs. sales vs. other taxes) |
| **Political feasibility:** the approval path, and the level of organized opposition (high, medium or low) | The approval path per alternative, in the outline's three categories (constitutional amendment; statutory tax increase; statutory change to state spending or revenue allocation). Opposition ratings stay in the memo |
| **Equity:** taxpayer equity (similar properties taxed similarly regardless of purchase date) and government equity (benefits spread fairly across cities and counties) | Taxpayer equity: the gap between new and long-held commercial property (A3; reported from LAO, not modeled). Government equity: each city's share of A4's allocation (HCD completions), and what counties and special districts give up |
| **Cost:** the estimated annual change in state General Fund revenue or spending, weighed against the $15B+ deficits | Change in state General Fund spending per alternative, under each Prop 98 test |
| **Cost: self-funded** | Self-funded = no rise in state General Fund spending, checked under each Prop 98 test (`outputs/tables/self_funding.csv`). All three alternatives are |
