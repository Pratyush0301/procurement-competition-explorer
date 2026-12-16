# Public procurement platform: data feasibility check (2026-12-15)

Status: research only, no code written. Everything below was read at the source or measured with
one small API query; anything not checked is marked.

## Verdict
Feasible. TED (Tenders Electronic Daily) has open, anonymous access, a clear reuse licence and
fields for bids received, winner, value and procedure. The hard parts are the lack of corruption
labels, uneven data quality by country and the existence of similar public tools.

## Source: TED
- Access: anonymous search API (`POST https://api.ted.europa.eu/v3/notices/search`) and XML bulk
  packages by day or month, no sign-in (TED help page "Data reuse").
- Licence (TED legal notice): procurement notices "can be freely reused, for commercial or
  non-commercial purposes" under the Commission reuse decision of 12 December 2011; editorial
  content CC BY 4.0; metadata CC0. Acknowledge the source. Only notices in the Official Journal
  Supplement are authentic.
- Rate limits: a secondary source mentions 3 concurrent package downloads. Not checked at source.

## Measured: one week of contract award notices (3-7 March 2025)
- 6,131 award notices EU-wide in that week (about 300,000 a year, not yet checked over a year).
- First 100 returned (not a random sample; countries mostly PL, DE, FR, ES, CZ, IT):

| Field | Present in 100 |
|---|---|
| Buyer name, procedure type, CPV code | 100 |
| Winner name | 93 |
| Number of tenders received (BT-759) | 90 |
| Tender value | 72 |
| Winner company size | 47 |
| Result value per lot | 10 |

- Values come as parallel lists per lot, so lots must be aligned carefully.
- Completeness by country and year is unmeasured and probably uneven.

## Known data problems (from search results, not verified by me)
- A 2025 case study of TED data reports inconsistent metadata; a paper on French procurement says
  raw TED data needs substantial cleaning.
- Older notices use a different schema from current eForms notices.

## Existing tools (differentiation needed)
- opentender.eu / Global Public Procurement Dataset (72 million contracts, 42 countries, 2006-2021).
- Hungary's Red Flags tool (built on TED), EU public procurement data space dashboards.
- Published indicator research (Fazekas and Kocsis) with single bidding as a core red flag.
- EIB's CRIP robot is internal.
Not found: a public tool that adds model-based risk estimates with explanations and an
SME-facing "where is competition thin" view. One search only; this claim may be wrong.

## Evaluation
- There are no ground-truth labels for corruption. Single bidding can have innocent causes
  (few suppliers for complex products), so indicators are risk proxies, not findings.
- World Bank debarment list: no official API found, terms unclear, small overlap with TED. Not
  relied on.
- Feasible evaluation: how well a model predicts single bidding on later months from earlier
  ones; consistency with published indicator research; stability across countries and years;
  case checks on explained examples. Never "accuracy at finding corruption".

## Legal and ethical
- Winners can be natural persons (sole traders). Publish company-level results for legal entities
  only, with wording such as "risk indicator", and an explanation of limits next to every score.

## Open decisions
1. Scope: EU-wide for recent years, or two or three countries first.
2. Framing: integrity-risk explorer, or competition view for SMEs, or both.
