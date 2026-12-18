# Build options and indicative costs (round 2, 19 Dec 2026)

Purpose: give Luke a fair comparison of three ways Marsh could build the Group Onboarding Engine, with costs a non-technologist can check. Every price below is either a published list price (sourced) or a derived estimate (labelled). Vendor subscription prices are not published, so they are shown as a placeholder to replace with a quote.

## The three options

| | A. Extend MPOWER (Power Platform) | B. Buy a vendor onboarding portal | C. Build the engine on Azure (from the prototype) |
|---|---|---|---|
| What it is | Add onboarding tables, workflows and a partner portal (Power Pages) to the MPOWER CRM Marsh already runs | Subscribe to a general client-onboarding portal (e.g. Rocketlane, Moxo, OnRamp) and connect it to MPOWER | Harden the working prototype: a small Marsh-hosted service (API + web app) that reads pipeline from MPOWER and writes status back |
| Team and time (assumed) | 18 weeks: 2 Power Platform developers, 0.5 analyst, 0.3 project manager, 0.2 architect, 0.5 tester | 14 weeks: 1 developer (integration), 0.5 analyst, 0.3 project manager, 0.2 architect, 0.3 tester | 20 weeks: 2 developers, 0.5 analyst, 0.4 project manager, 0.3 architect, 0.5 tester, plus an independent penetration test |
| Running costs | Power Pages authenticated users: AU$299.30 per website per month per 100 users (list, ex GST). Internal users assumed already licensed for MPOWER. 0.2 FTE support | Vendor subscription (quote only; placeholder in the calculator) plus 0.2 FTE support | Azure hosting estimate (database, containers, key vault, logs, AI usage) plus 0.3 FTE support |
| Strengths | Inside Marsh's existing Microsoft stack; IT already supports it; one licence family | Fastest to a polished generic portal; vendor carries upkeep | Wealth-specific features already proven in the prototype (three-lens benchmarking, CGT both regimes, due-diligence scoring, rebalancing); code Marsh owns and can vet; runs in Marsh's Azure |
| Weaknesses | Calculation-heavy features (benchmarks, CGT) are awkward in low-code and may need Option C's engine behind it | Generic: no wealth-specific features; data held by a third party (outsourcing and CPS 230 due diligence); price unknown | Marsh must own and support custom code; needs an engineering owner |
| Share of the forecast gain it delivers (judgement) | 80% | 60% | 100% |

A sensible hybrid exists: MPOWER stays the system of record (as already designed), and Option C's engine supplies the calculations and partner portal. That is what the prototype already does.

## Day rates used (Australian dollars per day)

| Role | Rate | Source |
|---|---|---|
| Developer | 1,350 | Outsized analysis of 858 financial-services engagements, mid-career (6–10 years), reported by IT Brief Australia, 24 Mar 2026 |
| Business / technical analyst | 1,200 | Same |
| Project manager | 1,400 | Same |
| Architect | 1,448 | Talent International, "Top 10 contractor day rates in Australia in 2026" (Cloud Architect average), 6 Mar 2026 |
| Tester | 1,200 | Assumed at the analyst rate (no public figure found) |

Rates are what the market pays contractors; Marsh's internal or offshore rates may be lower. The calculator lets you change them.

## Published list prices

- Power Pages, authenticated users: AU$299.30 per website per month for 100 users, paid yearly, ex GST. Anonymous: AU$112.20 per 500 users. microsoft.com/en-au Power Pages pricing.
- Power Apps Premium: AU$29.90 per user per month, paid yearly, ex GST. microsoft.com/en-au Power Apps pricing.
- Dynamics 365 Sales: Professional AU$97.30, Enterprise AU$157.10, Premium AU$224.50 per user per month, paid yearly, ex GST. microsoft.com/en-au Dynamics 365 Sales pricing.
- Azure Container Apps consumption plan: monthly free grant of 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests (unit prices not rendered on the public page). azure.microsoft.com/en-au pricing.
- Azure Database for PostgreSQL Flexible Server, Burstable B1ms, Australia East: about US$19 per month on demand (third-party price tracker Bytebase; check in the Azure calculator).
- Vendor onboarding portals: OnRamp, Enboarder, Workday and others quote on request; Rocketlane prices per team member per month (Moxo, "How onboarding software pricing works", 12 Nov 2026). No reliable public price found, so the calculator uses a labelled placeholder.

## Derived build costs (before contingency)

- A: dev 180 days × 1,350 = 243,000; analyst 45 × 1,200 = 54,000; PM 27 × 1,400 = 37,800; architect 18 × 1,448 = 26,064; tester 45 × 1,200 = 54,000. Total ≈ AU$415k.
- B: dev 70 × 1,350 = 94,500; analyst 35 × 1,200 = 42,000; PM 21 × 1,400 = 29,400; architect 14 × 1,448 = 20,272; tester 21 × 1,200 = 25,200. Total ≈ AU$211k, plus the vendor subscription.
- C: dev 200 × 1,350 = 270,000; analyst 50 × 1,200 = 60,000; PM 40 × 1,400 = 56,000; architect 30 × 1,448 = 43,440; tester 50 × 1,200 = 60,000; penetration test 25,000 (assumption). Total ≈ AU$514k.
- Default contingency 20%.

## How the benefit is counted

The calculator uses the beta's Forecast model (same assumptions, editable there): revenue earned with the engine minus revenue earned with today's process, month by month to December 2028. It counts only months after the option is live (start date + build weeks), multiplied by the option's share of the gain. This is revenue, not profit, and is a hypothesis until cycle times are baselined in Phase 0.

## Sources
- https://www.microsoft.com/en-au/power-platform/products/power-pages/pricing
- https://www.microsoft.com/en-AU/power-platform/products/power-apps/pricing
- https://www.microsoft.com/en-au/dynamics-365/products/sales/pricing
- https://azure.microsoft.com/en-au/pricing/details/container-apps/
- https://www.bytebase.com/dbcost/azure-flexible/instance/B1ms/
- https://itbrief.com.au/story/australian-finance-firms-pay-top-rates-for-specialists
- https://www.talentinternational.com/blog/top-tech-contractor-day-rates-australia/
- https://www.moxo.com/blog/onboarding-software-pricing
