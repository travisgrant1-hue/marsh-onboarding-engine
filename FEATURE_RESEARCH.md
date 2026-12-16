# Feature research: making the Group Onboarding Engine best in class

Prepared 14 December 2026 for the Marsh Investments Group Onboarding Engine beta.
This builds on `COMPETITOR_RESEARCH.md`, which covers portals, benchmarking, REP 849 performance findings, RG 234 and adviser demand. That material is not repeated here.

**How to read this.** Every feature or figure below comes from a vendor page, regulator document, ATO page, ASX filing or industry survey listed in Section 9. **Vendor claims** are marked as vendor claims: they are self-reported, usually without a baseline or method. Anything I could not confirm is marked **[unverified]**. Nothing here is tax or legal advice. The CGT material needs sign-off from Marsh Tax and Legal before it goes into adviser-facing tooling.

---

## 1. Executive summary

1. **Transition tooling is the most valuable addition, and the regulator is watching it.** ASIC reviewed 50 SMA advice files (REP 849, Dec 2026). In 34 of 50 the SMA cost more than the client's existing arrangements. 26 of 50 did not show compliance with the best interests duty, and 13 had inadequate replacement-product disclosure (s947D). ASIC said advisers "should not transition clients into SMAs in bulk." Platforms already offer CGT parcel modelling (HUB24, Praemium), a keep/sell/buy planner (Netwealth) and partial in-specie transfers (Expand). What none of them publicly offers is a **per-client transition evidence record**: costs before and after, CGT, existing product investigated, benefits, and adviser sign-off. Marsh should give advisers the data and the record. The advice judgement stays with the adviser, because Marsh does not give personal advice.
2. **The CGT reform makes tax-year-aware staging urgent for the 2027 pipeline.** From 1 July 2027, the 50% discount for resident individuals and trusts is replaced by cost-base indexation for gains accruing from that date. Individuals also face a 30% minimum tax on certain net capital gains. Assets held on 1 July 2027 are treated as sold and reacquired at market value, with the earlier gain deferred until actual disposal. The first-stage Act is law. The apportionment alternative to market valuation is still being developed. Any transition that straddles 30 June 2027 (Finlinx, Oxlade) needs modelling under both regimes.
3. **Outside wealth, the bar for B2B onboarding has five parts:** a client-facing status portal, document requests with e-signature, reusable due-diligence answers, task ownership with due dates, and time-in-stage analytics. In Celent's 2025 survey (409 banks, cited by nCino), commercial onboarding took 49 days on average. Document collection was the #1 abandonment point (79%), and 43% of banks ranked self-service portals as their top investment. Vendor claims of 54–60% faster onboarding (nCino, Moxo, Rocketlane) are unbaselined and should not be quoted as Marsh targets.
4. **Forecasting should move from static stage percentages to calibrated, time-phased forecasts.** Good practice calibrates stage probabilities from history (win rate by stage-entry date). It also keeps the forecast category (Pipeline, Best case, Committed) separate from the process stage, and forecasts by **month of first dollar** rather than signing. Little's Law (work in progress = throughput × cycle time) gives a defensible capacity model. MPOWER runs on Dynamics 365, which already has forecast categories and, with premium licensing, predictive forecasting.
5. **AI in Australian advice is still mostly meeting notes and retrieval.** In the Iress/Signal survey (Oct 2026, 800+ ANZ advice professionals), 81% use AI for meeting and file notes, only 7% have AI embedded across most workflows, and 30% say checking outputs eats much of the time saved. The leading products are retrieval-style:
   - Iress Xplan Porter AI: natural-language retrieval of client information (Nov 2026).
   - Netwealth Nova: answers drawn only from approved Knowledge Centre guides, with source links and human escalation.
   - Netwealth's acquisition of Paradino (Sept 2026): file notes, SOA drafting and a conversational assistant.

   The engine's Q&A should follow the same pattern: grounded in engine records, citing its source, scoped by role, logged, and stopping at the edge of the data. Govern it against ASIC REP 798's 11 questions.
6. **Licensee due diligence can be largely pre-filled.** I found no public IMAP, AIST or ASFA DDQ for **licensees onboarding to a managed account provider**. The nearest standards run the other way (super funds or investors assessing managers): the ASFA Operational Due Diligence Guidance Note (May 2026, developed with Mercer among others), the FSC/AIST questionnaire and the AIMA DDQs. Section 7 adapts them. ASIC's Financial Advisers dataset is refreshed weekly on data.gov.au and can pre-fill adviser, licensee, AR and disciplinary fields. RG 126 sets PI minimums. The re-made MDA relief (RG 179 / Instrument 2026/720) adds a 13-month review and phases out quarterly reports after 30 June 2027, which matters for MDA mandates.

---

## 2. Feature backlog

Priority: **Must** = needed for credibility or regulatory defensibility in 2027. **Should** = clear evidence of value, build in 2027. **Could** = differentiator once the basics are in.

| # | Feature | What best-in-class does | Evidence / source | Priority |
|---|---|---|---|---|
| T1 | **Per-client transition evidence record** ("benefits demonstrated" file) | Captures the existing product investigated, like-for-like costs before and after (excluding advice fees), CGT estimate, other consequences (loss of benefits, exit costs), stated benefits, and adviser sign-off. Exports to the SOA/ROA. | REP 849 pp. 29–36 (34/50 costlier, 26/50 BID not shown, 13/50 s947D gaps; compliant file listed CGT deferral, beneficial ownership, track record, reasonable fees). RG 175.99–.105 (switch disclosure). No platform shows this publicly. | **Must** |
| T2 | **Book-level transition analyser** | Upload a holdings file per client: map holdings to the model (keep, sell or buy), flag non-transferable assets, estimate realised gains and losses by parcel method, and show residual tracking difference. | Netwealth Managed Account Planner (keep/sell/buy; parcel selection on transfer in; incompatible assets greyed out). HUB24 (FIFO / Min Gain / Max Gain). Praemium (highest cost, lowest cost, specific lot). | **Must** |
| T3 | **Tax-year staging planner** | Splits the sell-down across tax years and dates (e.g. wait until 12-month discount eligibility; defer to a lower-income year). Shows the CGT difference of delay. Now also models pre- and post-1 July 2027 treatment. | HUB24 7/14/28/60-day CGT delay modelling. Praemium What-if Trading Analysis. ATO CGT reform page (1 July 2027 deemed disposal). Netwealth guide case: "sell down a quarter, roll it over, invest." | **Must** |
| T4 | **In-specie transfer tracker** | Per asset and per client: form status, third party, expected business days by asset type, exceptions (price outside tolerance, stale dates). | Macquarie timeframes (listed 3–5 business days; managed funds 10 direct / 20 platform; international 5–15; fixed income 5–6). Macquarie tolerance: purchase price within 5% of close, date within 60 days. HUB24 "complete and track all in-specie transfer and rollover forms." | **Should** |
| T5 | **Take-up curve by group** | Tracks % of identified clients and FUM migrated against plan, by month. | HUB24 case study: 40% migrated by year 2, 89% by year 3. Lonsec: "12 month to two-year process." Large firms take up to 2 years to reach 80% (IMAP webinar, prior file). | **Must** |
| T6 | **Wash-sale and 12-month guardrails** | Warns when a planned loss sale is re-bought within a short window, or a sale lands just before 12-month eligibility. | ATO TR 2008/1 (wash sales, Part IVA). ATO CGT discount page (12-month rule excludes the acquisition and event days). | **Should** |
| O1 | **Client-facing status portal** | The adviser or licensee sees stage, next action, owner, due date and blockers, without a login burden. | Moxo (no-password client access, flows, due dates). Celent via nCino: 43% of banks rank self-service portals as top investment. Salesforce FSC Stage Management (stage transparency). | **Must** |
| O2 | **Document requests and e-signature in-flow** | Request a document against a checklist item, validate on upload, sign in place, and record version and signatory. | Salesforce FSC (Document Checklist Items, Document Validation, digital signature). Moxo (requests, eSign, approvals). Forrester TEI of DocuSign (AU) [vendor-commissioned]: NIGO 25% → 2.5%, 84% of agreements completed in one day. | **Must** |
| O3 | **Reusable DDQ answer bank** | The licensee answers once; answers are versioned, carry an expiry date, and are reused for each new mandate or annual refresh. Changes are diffed. | DiligenceVault (versioned knowledge bank tracked for expiry; supports AIMA, ILPA and 20+ formats). FSC/AIST questionnaire aimed to "prevent repetition of work." | **Should** |
| O4 | **Register pre-fill and monitoring** | Pre-fill adviser, licensee, AR, qualifications and disciplinary fields from the ASIC Financial Advisers dataset. Re-check weekly and alert on changes. | data.gov.au ASIC Financial Advisers dataset (weekly upload; fields include licence, AR, CPD failure year, disciplinary action). | **Must** |
| O5 | **SLA and time-in-stage analytics** | Planned versus actual per stage and per gate, ageing, bottleneck frequency, and the cycle-time distribution (median and 80th percentile, not just the mean). | Fenergo (dashboards of caseload, tasks needing attention, team productivity). Moxo KPIs (task turnaround, bottleneck frequency, completion rate). Rocketlane (time-to-value between milestones). | **Must** |
| O6 | **Policy-driven requirements** | Checklist items switch on by mandate type and risk (e.g. MDA adds the RG 179 investment program; own-AFSL versus AR changes the DD set). | Fenergo (rules determine which steps are automated; policies embedded in the journey). Salesforce Document Matrices. | **Should** |
| O7 | **Auto-create the project from CRM win** | When MPOWER marks an opportunity won, create the mandate, plan and tasks from a template. | Rocketlane / SupportLogic case [vendor claim]: projects auto-created from Salesforce closed-won; go-live was 112 business days before the switch. | **Should** |
| F1 | **Calibrated stage probabilities** | Probability = historical win rate of mandates that entered each stage. Until there is enough history, show defaults as labelled assumptions. | Databox method (win rate by stage-entry date). Static defaults "typically based on assumptions." | **Must** |
| F2 | **Forecast category separate from stage** | Pipeline, Best case, Committed and Omitted are set by the owner. Stage reflects process. | Dynamics 365 Sales forecast categories (MPOWER is Dynamics). | **Should** |
| F3 | **Time-phased revenue forecast** | Expected revenue = FUA × bps × probability, placed in the month of projected first dollar, with slippage history per mandate. | Dynamics predictive forecasting splits closed won / predicted from open / predicted from new, recalculated every 7 days. Engine already computes revenue at risk. | **Must** |
| F4 | **Capacity model** | Work in progress = throughput × cycle time, plus effort-hours per stage per role, so Legal, Investments and Ops gate load is visible before it bites. | Little & Graves, "Little's Law" (steady-state conditions). | **Should** |
| F5 | **Forecast accuracy tracking** | Monthly forecast versus actual, by owner and stage. | Gartner: only 45% of sales leaders have high confidence in forecast accuracy; 47% say their data is high quality. | **Could** |
| A1 | **Grounded natural-language Q&A over engine data** | "Which mandates are blocked at Legal?" or "What CGT did we estimate for Finlinx tranche 2?" Answers cite the records used, respect role permissions, and say "not in the data" when it isn't. | Iress Xplan Porter AI (NL retrieval across the platform). Netwealth Nova (answers from approved guides with source links and escalation). | **Should** |
| A2 | **Meeting-to-actions** | Turns IAC and onboarding meeting notes into minutes, actions and owners for review. | Iress Meeting Assist AI. Paradino Athena AI (file notes from transcripts). 81% of advice AI users use it for notes (Iress/Signal). | **Should** |
| A3 | **AI register and evaluation log** | Inventory of each AI use, owner, risk rating, human-review rule, test set and incidents, mapped to REP 798's 11 questions. | ASIC REP 798. APRA letter (30 Apr 2026: human involvement for high-risk decisions). | **Must** |
| D1 | **Licensee DDQ (Section 7) with risk scoring** | Structured questions with evidence uploads and red-flag rules, feeding the Stage 2 gate. | ASFA ODD GN (May 2026). AIMA. FSC/AIST. RG 126. RG 179. ASIC v RI Advice. | **Must** |
| D2 | **MDA compliance calendar** | For MDA mandates: 13-month investment program review, annual statement and audit within 3 months of year end, end of quarterly reports after 30 June 2027. | RG 179 (v2, 30 Sept 2026) RG 179.121–.125, .152–.157. Instrument 2026/720. | **Should** |

---

## 3. Area 1: Portfolio transition tools

### 3.1 What the leaders offer (new detail beyond the prior file)

| Provider | Verified transition features | Not found / unverified |
|---|---|---|
| **HUB24** | **Four-step transition model.** (1) Plan: HUB24 analyses the client base and provides a project plan; roles include platform fee comparison, in-specie requirements, asset cost-base data, stamp duty calculations and insurance transfer requirements. (2) Set up: SOA templates with "tools, calculators and template text"; pre-populated application, in-specie, rollover and FSC forms. (3) Implement: "detailed reports via our migration tracker"; liaises with a practice "Transitions Champion" and third parties. (4) Ongoing support, plus a six-week training program. **Tax:** models FIFO, Min Gain and Max Gain, then "automates the most appropriate parcels to be sold"; estimates the CGT impact of delaying switches with "7-, 14-, 28-, and 60-day modelling." In-specie in and out of managed portfolios, with netting. Clients keep beneficial ownership in their own HUB24 Invest accounts. | Staged transition across tax years as a named feature **[not found]**. Contents of the migration tracker **[unverified]**. |
| **Praemium** | Parcel selection (highest cost, lowest cost, specific lot). Tax-loss harvesting. **What-if Trading Analysis** gives "scenario-based calculations" using the same CGT engine as reporting, and can time sales into lower-income years. Reports show unrealised gains and discount eligibility. | In-specie transfer handling not described on the tax page. |
| **Netwealth** | **Managed Account Planner** shows which holdings are kept, sold and bought. Advisers select individual tax parcels on transfer in. Incompatible assets are greyed out. A "don't buy" preference stops re-purchase. Minimum trade size by $ or %. A rebalance shows a second wave of buys once sale proceeds settle. In-specie out by model, by asset or in full. Netwealth's transition guide (practice case studies) covers staged sell-down, satellite funds kept to mirror the allocation during transition, DocuSign for documents, a tracking spreadsheet, and Lonsec's view that transition is "typically a 12 month to two-year process." | Tax-aware rebalancing not described. |
| **Expand** | Partial transfer of a platform asset into an SMA or MDA, by dollar amount. Split across several models (one transfer per model). Save as draft. SMA-to-SMA transfers are full balance only. | CGT tooling **[not found]**. |
| **Macquarie Wrap** | Asset transfer timeframes as a guide (business days): domestic listed 3–5; international 10–15 (issuer sponsored) or 5–10 (broker); managed funds 10 (direct) or 20 (platform/custodian); domestic fixed income 5–6. In-specie to Wrap requires a purchase price within 5% of the closing price and a purchase date within 60 days of receiving the documents. | In-specie directly into an SMA model from outside **[not confirmed on the page]**. |
| **BT Panorama** | Managed accounts playbook: transitions "typically done in stages." The BT Transitions team offers pricing comparisons, project planning, staff training, prioritised implementation and "detailed tracking." It recommends an internal owner, client segmentation and a per-client transition plan. | CGT or in-specie tooling not described. |
| **Lonsec / Evidentia** | Thought leadership (Sept 2026) treats implementation (rebalancing, cash, transition management, execution) as a differentiator, noting that "two advisers investing in the 'same' model portfolio on different platforms may experience different outcomes." | A Lonsec transition tool **[not found]**. |
| **Morningstar** | Bespoke OCIO implementation includes client transition comms (prior file). | Transition analytics **[not found]**. |

**Gap Marsh can fill.** Platforms provide the mechanics: parcels, transfers and trades. Nobody publicly provides an **asset-consultant view across platforms** that ties the transition plan to the evidence the adviser needs under REP 849. That is also where Marsh's governance positioning is strongest.

### 3.2 What ASIC expects (switching and best interests)

- **REP 849 (2 Dec 2026), advice file review** (50 files, 12 advisers, 10 licensees):
  - 34/50 SMA costlier than existing arrangements (like-for-like, excluding advice fees); 7 cheaper, 3 similar, 6 invested from cash (p. 32).
  - 26/50 did not show compliance with the best interests duty (s961B). Main gaps: not basing judgements on the client's circumstances, **not investigating products including existing ones**, and not identifying objectives (p. 29).
  - 23/50 raised appropriate-advice concerns (s961G). 17/50 did not prioritise the client's interests (s961J). 13/50 had inadequate replacement-product disclosure (s947D) (pp. 29–30).
  - Case study 3: the adviser did not consider CGT of close to 15% of the client's annual living expenses (p. 31).
  - Case study 7 (compliant file): the stated benefits were possible CGT deferral, beneficial ownership, a reasonable track record and reasonable fees (p. 36).
  - Advisers "should not transition clients into SMAs in bulk" without considering individual circumstances (p. 5).
  - Licensees must oversee advisers and have adequate conflict arrangements, and ASIC will ask licensees to review and remediate (pp. 5, 25).
- **RG 175 (Nov 2024), replacement product advice.** The SOA should show the existing product was considered and cover the cost of the switch, benefits that may be lost and other significant consequences, with "a concise summary of the costs and benefits of making the switch" (RG 175.99–.105). Further-advice records are kept for seven years (RG 175.94(b)).
- **Design implication.** The transition record (T1) should mirror these headings exactly:
  - existing product investigated
  - costs before and after (like-for-like)
  - CGT and transaction costs
  - benefits lost
  - benefits gained
  - client-specific rationale
  - adviser sign-off

  Retain it for at least seven years. Marsh supplies data and analysis. The adviser makes and owns the recommendation.

### 3.3 CGT mechanics that drive transition design

- **In-specie into an SMA or IDPS-style account.** HUB24 states clients keep beneficial ownership of assets in managed portfolios. ITAA 1997 s104-10(2) provides that a change of ownership does not occur if you stop being the legal owner but remain the beneficial owner. In-specie transfers where beneficial ownership is unchanged are therefore generally not a disposal **[statutory text not fetched this session; confirm with Marsh Tax per structure]**.
- **Moving out of a unitised managed fund** (redeeming units to buy the SMA) is a disposal. HUB24 notes that switching between funds crystallises CGT. Embedded gains in the old fund can make an in-specie move impossible.
- **Timing.** For a sale under contract, the CGT event occurs at the contract date (trade date), not settlement. The 12-month count excludes both the acquisition day and the event day (ATO).
- **Losses first.** Capital losses are applied before the discount (ATO).
- **Wash sales.** Selling and quickly re-buying the same or substantially similar asset to create a loss can attract Part IVA (ATO, TR 2008/1). The staging planner should flag it.

### 3.4 CGT rules table (with ATO sources)

| Taxpayer | CGT discount today (asset held ≥12 months) | From 1 July 2027 (first-stage reform, now law) | Source |
|---|---|---|---|
| Resident individual | 50% | 50% discount replaced by **cost-base indexation** for gains accruing on or after 1 July 2027. **Minimum 30% tax** on certain net capital gains for individuals. | ATO CGT discount page. ATO CGT reform page. Baker McKenzie (Jul 2026). |
| Australian trust (gain flowing to individuals) | 50% | Indexation replaces the discount for post-1 July 2027 gains. A separate 30% minimum tax on discretionary trust distributions from 1 July 2028 is **announced, not legislated**. | ATO CGT discount. ATO CGT reform. Baker McKenzie. |
| Complying super fund (incl. SMSF) | 33⅓% (one-third) | Indexation **does not** apply to super funds. The one-third discount is not reported as changed by the first-stage Act in the sources reviewed **[verify]**. | ATO CGT discount page ("Complying super funds: 33.33%"). ATO SMSF capital gains page ("discount of one-third"). Baker McKenzie. |
| Company | None ("Companies can't use the CGT discount") | Indexation does not apply to companies. | ATO CGT discount. Baker McKenzie. |
| Foreign or temporary resident | No discount for gains after 8 May 2012 (apportioned for resident periods) | Indexation does not apply. | ATO CGT discount. Baker McKenzie. |
| **Assets held on 1 July 2027** | — | Treated as sold and reacquired at market value on 1 July 2027. The pre-1 July gain keeps current rules (incl. the 50% discount subject to the 12-month rule) and is **deferred** until actual disposal. The apportionment alternative to valuation "is still being developed." Pre-CGT assets (before 20 Sept 1985) become taxable for gains from 1 July 2027. | ATO CGT reform. Baker McKenzie. |
| Other rules | Discount needs 12 months' ownership, excluding acquisition and event days. Event time is the contract date. Losses are applied before the discount. Pre-21 Sept 1999 assets may use indexation instead. Discount may be denied for non-widely held entities (<300 members). | Unchanged: the meaning of a CGT asset, the CGT event framework and the main residence exemption. | ATO CGT discount. ATO CGT reform. |

**Transition implications to model in T3** (analysis, not tax advice):
- A sell-down before 1 July 2027 crystallises gains under the 50% regime.
- A holding kept past 1 July 2027 locks in a market-value step for the pre-July gain under the old rules, and later growth is taxed under indexation and the 30% minimum.
- For super-fund clients, the one-third discount logic appears unchanged **[verify]**.
- The engine should show both scenarios side by side for any tranche scheduled near 30 June 2027 and record which one the adviser chose.

---

## 4. Area 2: B2B onboarding platforms outside wealth

### 4.1 Feature patterns that set the bar

| Pattern | Who does it (verified) | Relevance to the engine |
|---|---|---|
| **Guided, policy-driven journeys** | Salesforce Financial Services Cloud: Discovery Framework, Document Matrices, Document Checklist Items, Stage Management with stage transition criteria, Integration Orchestration, OmniStudio templates. Fenergo: rules decide which steps are automated; policies and controls embedded in the journey; onboarding can start from a self-service portal or front-office CRM via API. | Make checklist items conditional on mandate type, licensee structure and risk (O6). |
| **Document collection with validation** | Salesforce FSC Document Validation checks uploads against KYC/KYB data. Moxo: "Document requests, forms, and uploads, with intelligent alerts"; AI "Reviewer" checks submissions for completeness. | Collection is the #1 abandonment point (Celent, 79%), so validate on upload. |
| **E-signature in the flow** | Salesforce FSC (sign forms on the spot). Moxo (eSignatures, approvals, acknowledgements). DocuSign. | Agreements, DDQ attestations and the transition record. |
| **Client-facing portal without login friction** | Moxo: "No accounts, no passwords, nothing download required"; branded; SOC 2 Type II, SAML SSO, audit trail. | Adviser and licensee status view (O1). Marsh security will still need SSO or magic-link review. |
| **Case and task management with workload views** | Fenergo: dashboards of each user's caseload and tasks needing attention; manager views of team productivity. | Gate owners in Legal, Investments and Ops. |
| **Reusable due-diligence content** | DiligenceVault: versioned knowledge bank "tracked for expiry," AI drafting from the library, multi-step approvals; supports AIMA, ILPA, INREV, PRI, ICI and 20+ formats. AIMA and FSC/AIST standardised questionnaires exist to cut duplication. | O3: licensees answer once and refresh annually. |
| **Project auto-created from CRM** | Rocketlane: projects created with phases and tasks when a Salesforce deal closes; "Interval IQ" measures time between milestones. | O7 via MPOWER (Dynamics 365). |
| **Cycle-time analytics** | Moxo KPIs: time to value, completion rate, task turnaround, bottleneck frequency, satisfaction. Fenergo productivity insights. | O5. Report median and 80th percentile per stage and gate. |

### 4.2 Industry benchmarks (surveys, not vendor product claims)

- **Celent 2025** (409 respondents, cited by nCino, Nov 2025):
  - Commercial onboarding averages **49 days**.
  - Abandonment is **7.7%**, above 10% at Tier 1 banks.
  - Document collection is the #1 abandonment point (**79%**), and KYC/KYB the #2 frustration point (65%).
  - **31%** have mostly or fully manual workflows.
  - **43%** rank self-service portals as their top investment.
  - Average spend is $15.9m a year, about $14,700 per client.
- **Fenergo** (600 senior decision-makers, Aug 2025, published 7 Oct 2025):
  - **70%** of firms lost clients in the past year because of slow or inefficient onboarding, up from 48% in 2023.
  - Abandonment is about 10%.
  - UK corporate banks average **more than six weeks**.
  - AI use in KYC/AML rose from 42% to 82%.
  - Note: Fenergo is a vendor running its own survey.

### 4.3 Vendor claims (treat as marketing, not benchmarks)

| Vendor | Claim | Caveat |
|---|---|---|
| nCino | "54% Faster Account Opening," "40% Reduction in Operational Costs," "92% Improvement in Customer Satisfaction" | No customer, baseline or method on the page |
| Moxo | "60% faster onboarding achieved by tracking key metrics and automating workflows" | No source or baseline |
| Rocketlane | SupportLogic: "60% improvement in time-to-value"; go-live previously 112 business days | Single customer story, no end figure |
| DocuSign (Forrester TEI, AU) | NIGO 25% → 2.5%; 84% of agreements completed in one day; internal process "90% more productive" | Forrester study hosted by DocuSign; who commissioned it is not stated on the page (TEIs are normally vendor-commissioned) **[unverified]** |
| Fenergo | "Reduced time to onboard" | Unquantified on the product page |

**Recommendation.** Keep the design spec's stance that targets are hypotheses until baselined on Finlinx and Chesterfields in Q1 2027. Use the vendor claims only as "what others say is possible."

---

## 5. Area 3: Pipeline forecasting and capacity planning

**What good looks like:**

1. **Stages with exit criteria.** The engine's gates already do this. A mandate can't advance without the gate evidence, which is what makes stage-based probabilities meaningful.
2. **Calibrate probabilities from history.**
   - Win rate for a stage = mandates that entered the stage and were won ÷ all closed mandates that entered it, measured by **stage-entry date** so recent closes don't skew the rate (Databox).
   - Static defaults are "typically based on assumptions" and overstate forecasts.
   - Marsh has little history, so show default probabilities as **labelled assumptions** and replace them once about 20–30 closed mandates exist **[threshold is my judgement, not sourced]**.
3. **Separate forecast category from stage.** Dynamics 365 Sales uses Pipeline, Best case, Committed, Omitted, Won and Lost. Won and Lost are set automatically on close, and totals roll up the manager hierarchy. Because MPOWER is Dynamics, sync the category rather than inventing a new one.
4. **Forecast revenue by month of first dollar, not signing.**
   - Expected revenue = FUA × margin bps × probability, placed in the projected go-live month.
   - Ramp by the take-up curve (T5), since migration is gradual (HUB24 case: 40% by year 2, 89% by year 3).
   - Dynamics predictive forecasting splits the prediction into "closed won," "predicted from open" and "predicted from new," and recalculates every seven days. It requires predictive opportunity scoring and premium forecasting licensing.
5. **Track slippage.** Record each change to the projected go-live date and its reason. Revenue at risk (already in the beta) should accumulate per slip.
6. **Capacity model.**
   - Little's Law: average WIP = throughput × average cycle time, valid under steady-state conditions (Little & Graves).
   - Illustration: if each onboarding FTE completes one mandate a month and the average cycle is six months, they carry about six concurrent mandates. Doubling "concurrent mandates per FTE" (a scorecard target) therefore needs either halving cycle time or doubling throughput.
   - Add effort-hours per stage per function (Legal, Investments, Ops, Platform) to see which gate becomes the constraint when Oxlade-sized mandates land.
7. **Measure forecast accuracy and data quality.** Gartner found only 45% of sales leaders have high confidence in forecast accuracy, and 47% rate their data as high quality. It recommends a culture of process compliance and measuring data quality routinely. Show forecast versus actual monthly, plus a data-completeness score per mandate.

---

## 6. Area 4: AI in adviser and managed-account workflows (Australia)

### 6.1 Concrete use cases in market

| Provider | Use case (verified) | Date |
|---|---|---|
| **Iress Xplan** | **Porter AI**: natural-language assistant to retrieve client information across the platform without switching screens. **Meeting Assist AI**: post-meeting summaries, talking points and actions for adviser review. Progressive rollout across the UK, Australia, South Africa and Canada. | Announced 16 Nov 2026 |
| **Netwealth Nova** | Built into live messaging. Answers how-to questions with "summarised answers from approved Knowledge Centre guides" and source links. Escalates complex questions to a human. Transcripts saved and downloadable. | 2026 Q2 update |
| **Netwealth Research Hub** | AI-generated daily market recaps, "Stock Stories" and peer comparisons. | 2026 Q3 update |
| **Netwealth / Paradino** | Acquisition (ASX, 15 Sept 2026). Athena AI produces file notes from recordings, strategy papers for paraplanner review, and SOAs/ROAs from practice templates. Agentic data extraction and an "in-product conversational AI assistant and knowledge base for unstructured client data." 535 subscribers (Aug 2026), 336 advice businesses, ARR $1.6m. | Sept 2026 |
| **HUB24 myhub** | Covered in the prior file (AI-enabled ecosystem, pilot 1H FY27). | — |
| **Morningstar** | Press release "Morningstar Introduces AI Assistant Built into the Advisor Workflow" (Business Wire, 9 Mar 2026). Australian availability and features **[unverified: not fetched; appears US-focused]**. | Mar 2026 |
| **Lonsec** | iRate revamp reported. Any AI features **[unverified]**. | — |

### 6.2 Adoption reality (Iress and Signal Advisory, 15 Oct 2026, 800+ ANZ advice professionals)

- 7% have AI embedded across most workflows. 72% are piloting or beyond.
- 81% use AI for meeting and file notes, versus 8% for SOA generation. 89% use general-purpose assistants.
- 30% of users say checking outputs consumes much of the time saved. Only 28% have measured time or cost impact.
- Half cite poor integration. 43% would rather wait for AI inside software they already use. 64% say regulators have not given enough clarity.
- 48% would accept AI recommendations if a person reviewed everything first.

**Implication.** Build AI into the engine where the data already lives. Measure hours saved from day one, which matches the existing scorecard. Design for fast human verification, with citations and diffs, because verification cost is the main drag.

### 6.3 Design pattern for natural-language Q&A over engine data (A1)

- **Grounded.** Answer only from engine records (mandates, stages, gates, documents, clause checks, transition plans, model versions) and approved Marsh documents. Cite the record IDs and documents used, the way Nova links to source guides.
- **Scoped.** Enforce the same role permissions as the UI. An adviser sees only their group. No client-level PII until Phase 3 (consistent with the design spec).
- **Honest about limits.** Return "not in the data" rather than guess. Escalate to a named human, as Nova does.
- **Logged.** Store the question, answer, sources, model version and user, flagged `aiAssisted` in the AuditEvent table.
- **Evaluated.** Keep a fixed test set of questions with known answers. Re-run it on every model or prompt change and record the results in the AI register (A3).

### 6.4 Governance expectations

- **ASIC REP 798 "Beware the gap" (29 Oct 2024):**
  - Reviewed 23 licensees and 624 AI use cases; 57% were under two years old or in development.
  - Generative AI was 5% of current and 22% of in-development use cases.
  - Only 12 licensees had policies referencing fairness, and 10 referencing disclosure of AI use to consumers.
  - In two licensees, governance lagged adoption ("the greatest source of risk"). 61% planned to increase AI use within 12 months.
  - ASIC's **11 questions** for licensees: taking stock; strategy; ethics and fairness; accountability; risk; alignment; policies and procedures; resourcing; oversight and monitoring; third parties; regulatory reform (pp. 35–36).
  - Use these 11 questions as the column headings of the engine's AI register (A3).
- **APRA letter on AI (30 Apr 2026):** board AI literacy, AI strategy aligned to risk appetite, third-party and concentration risk, "human involvement for high-risk decisions and accountability," security testing, and second-line assurance.
- **ASIC 26-092MR (8 May 2026), cyber and frontier AI:** cyber resilience is "a core licensing obligation." The letter is to be tabled at board and risk committees. Licensees should manage third-party risk, exercise incident response plans and review user access. This applies to the engine itself and is a DDQ theme for licensees.

---

## 7. Area 5: Licensee due diligence

### 7.1 What standards exist

- **No public IMAP, AIST or ASFA DDQ** for an advice licensee onboarding to a managed account provider was found **[not found after searching IMAP, ASFA, FSC]**.
- **ASFA Operational Due Diligence Guidance Note** (May 2026; working group included JANA, Mercer, IFM, Robeco, NGS Super, ART, HESTA, Gilbert + Tobin). It replaces the former AIST note and is aligned to SPS/SPG 530 and CPS/CPG 230. Topics:
  - C.1 organisation and ownership
  - C.2 personnel
  - C.3 governance (risk, compliance, breaches, conflicts)
  - C.4–C.5 trading and operations
  - C.6–C.7 valuations
  - C.8 IT and security (cyber, data, **AI**, spreadsheets)
  - C.9 BCP/DR
  - C.10 service-provider oversight
  - C.11 ESG

  Example questions: MFA used where enabled; regulator issues; fit-for-purpose service providers; how critical staff are determined.
- **FSC/AIST questionnaire and FAQ** for fund managers. Same topic set plus reporting. Aim: "simplify the process, prevent repetition of work."
- **AIMA DDQs** (members only): modular, including Short Form Manager, governance and operations modules, plus a "Managed Account" short form for private credit.
- **Regulatory anchors for licensee checks:**
  - s912A(1) general obligations.
  - AFCA membership, with ASIC notified within 10 business days of joining.
  - RG 271 internal dispute resolution.
  - RG 126 compensation: PI "adequate"; at least $2m per claim and in aggregate where retail revenue is ≤$2m, otherwise roughly matching retail revenue up to $20m; must cover AFCA awards, all representatives, and fraud and dishonesty; at least one automatic reinstatement; run-off cover **not** required.
  - Reportable situations to ASIC, generally within 30 days.
  - Registration of relevant providers.
  - RG 181 conflicts.
  - RG 104 risk management.
  - Cyber as a licence obligation (ASIC v RI Advice, 12 May 2022; ACSC Essential Eight recommended as a minimum).
- **RG 179 (v2, 30 Sept 2026) / Instrument 2026/720**, for MDA mandates:
  - Investment program in the MDA contract.
  - Best-interests clause.
  - Review at least every 13 months.
  - Electronic access to account information; quarterly reports are transitional only up to the quarter ending 30 June 2027.
  - Annual statement and audit report within three months of year end.
  - Conflicts controls such as independent investment committees (RG 179.75).
  - Non-compliance notification to ASIC within 30 days (was 10).

### 7.2 Ready-to-use licensee onboarding DDQ (24 questions)

Each question notes the evidence to request and the pre-fill source where one exists.

**A. Licensing and authorisations**
1. State the AFSL number, licensee name and ABN. Does the group hold its own AFSL or operate as authorised representatives of another licensee? Give AR numbers. *(Pre-fill: ASIC Financial Advisers and AR datasets; verify on ASIC Professional Registers.)*
2. Do the licence authorisations cover the services this mandate needs (personal advice on securities and managed investment products; MDA services if Marsh operates an MDA for your clients)? Attach the current licence conditions. *(RG 179.14, .43.)*
3. List every relevant provider who will use the portfolios, with adviser numbers, registration status, qualifications and any CPD failure year. *(Pre-fill: ASIC Financial Advisers dataset.)*
4. Has ASIC, AFCA or any other regulator imposed licence conditions, banning or disciplinary action on the licensee or any adviser in the last five years? *(Pre-fill: dataset disciplinary fields; ASFA ODD C.3.)*

**B. Complaints, breaches and compensation**
5. Confirm current AFCA membership number. Give the number of AFCA complaints and determinations in the last three years, with outcomes. *(s912A; RG 271.)*
6. Give the number of IDR complaints in the last 24 months by category, and median resolution time. *(RG 271.)*
7. List reportable situations lodged with ASIC in the last three years relating to investment advice, fees or managed accounts, and the remediation status. *(Breach reporting obligation.)*
8. Provide the PI certificate: insurer, limit per claim and aggregate, excess, retroactive date, and confirmation that it covers AFCA awards, all representatives, and fraud and dishonesty. *(RG 126 Table 4.)*
9. Are any client remediation programs open or planned, including any arising from ASIC's REP 849 review of SMA advice? *(REP 849 p. 5.)*

**C. Investment governance**
10. Describe the investment committee: members, independence, charter, meeting frequency, quorum and how minutes are kept. Attach the charter and the last two sets of minutes. *(RG 179.75; prior file: two-thirds of advisers rely on IC/CIO/licensee due diligence.)*
11. How is the APL governed, and how will Marsh portfolios be approved onto it and reviewed? Who has authority to add or remove a portfolio? *(Licensee DD on portfolio managers, REP 849 p. 25.)*
12. What benchmarks and performance objectives will the licensee use to judge the portfolios, and how often? *(REP 849 benchmark findings, prior file.)*

**D. Conflicts and remuneration**
13. Disclose any ownership, revenue-sharing, rebate or other financial link between the licensee, its advisers, platforms and Marsh or underlying managers. How are these conflicts controlled and disclosed to clients? *(RG 181; RG 179.66–.82; REP 849 conflicts focus.)*
14. Is the portfolio licensee-branded or adviser-branded? If so, what fees does the licensee or adviser receive from the portfolio itself, as opposed to advice fees?

**E. Advice process and client transition**
15. Describe how advisers decide a managed account is in a client's best interests. Specifically, how do they investigate the existing product, compare like-for-like costs, assess CGT, and document benefits lost and gained? Attach a de-identified SOA template. *(REP 849 pp. 29–36; RG 175.99–.105.)*
16. How many clients and how much FUM are proposed for transition, over what period, and in what tranches? Which clients are excluded (e.g. large embedded gains, SMSFs in pension phase, assets that can't be transferred)? *(T2/T5; HUB24, Lonsec timing.)*
17. Which platforms and which account types (super, pension, IDPS) will be used? Who is the platform's responsible entity? *(Prior file: 71% of inflows go to the primary platform.)*
18. Who is the practice's internal transition owner ("Transitions Champion")? What client communication plan is proposed? *(HUB24, BT playbook.)*

**F. Cyber, data and AI**
19. What cyber framework do you follow (e.g. ACSC Essential Eight)? Is MFA enforced on all systems holding client data? When was the last penetration test or cyber audit, and what were its main findings? *(ASIC v RI Advice; ASFA ODD C.8.)*
20. List cyber or privacy incidents in the last three years, including any notified to the OAIC, ACSC or ASIC, and the remediation taken. *(26-092MR; RI Advice.)*
21. Do advisers or staff use AI tools on client data? If so, which tools, under what policy, with what human-review rules and disclosure to clients? *(REP 798's 11 questions; ASFA ODD C.8 includes AI.)*
22. Is there a tested business continuity and incident response plan? When was it last exercised? *(ASFA ODD C.9; 26-092MR.)*

**G. Operations and service providers**
23. List material outsourced providers (paraplanning, administration, IT, platform administration). How is each overseen? *(ASFA ODD C.10.)*
24. Who are the authorised contacts for model changes, trade instructions and data feeds? What approval matrix applies? *(Engine API and roles.)*

**Suggested red-flag rules for the Stage 2 gate:**
- Lapsed or absent AFCA membership.
- PI below RG 126 minimums, or excluding AFCA awards.
- Open ASIC enforcement or remediation relating to switching or SMA advice.
- No investment committee charter where licensee-branded portfolios are proposed.
- No MFA on client-data systems.
- An adviser on the register with disciplinary action or a CPD failure in the last two years.

---

## 8. Quick wins for the beta

1. Add a **Transition** tab per mandate: tranche table (date, tax year, client count, FUM, estimated gains and losses under the 2026–27 rules and the post-1 July 2027 rules), the take-up curve, and the T1 evidence checklist.
2. Add **time-in-stage** and **80th-percentile cycle time** to the scorecard. Mark default stage probabilities as assumptions.
3. Load the **24-question DDQ** as the Stage 2 checklist, with red-flag rules and register pre-fill fields.
4. Add an **AI register** page with REP 798's 11 questions as columns. Start with two entries: intake extraction and contract clause check.

---

## 9. Sources

**Regulators, legislation and tax**
- ASIC REP 849 (2 Dec 2026): https://download.asic.gov.au/media/pughlkfy/rep849-published-2-dec-2026.pdf
- ASIC REP 798 Beware the gap (29 Oct 2024): https://download.asic.gov.au/media/mtllqjo0/rep-798-published-29-october-2024.pdf ; page: https://asic.gov.au/regulatory-resources/find-a-document/reports/rep-798-beware-the-gap-governance-arrangements-in-the-face-of-ai-innovation/
- ASIC RG 175 (21 Nov 2024): https://download.asic.gov.au/media/xdyfri0z/rg175-published-21-november-2024.pdf
- ASIC RG 126 (21 Nov 2024): https://download.asic.gov.au/media/dnahzkyt/rg126-published-21-november-2024.pdf
- ASIC RG 179 v2 (30 Sept 2026): https://download.asic.gov.au/media/rzkhdfs3/v2rg179-published-30-september-2026.pdf
- ASIC news, updated MDA relief (Instrument 2026/720): https://www.asic.gov.au/about-asic/news-centre/news-items/asic-updates-relief-for-managed-discretionary-account-service-providers
- ASIC AFS licensee obligations (financial advice): https://asic.gov.au/regulatory-resources/financial-services/financial-advice/running-a-financial-advice-business/afs-licensee-obligations/
- ASIC RG 271 IDR: https://asic.gov.au/regulatory-resources/find-a-document/regulatory-guides/rg-271-internal-dispute-resolution
- ASIC, What a Federal Court ruling on cybersecurity means for AFS licensees (RI Advice): https://asic.gov.au/about-asic/news-centre/articles/what-a-federal-court-ruling-on-cybersecurity-means-for-afs-licensees/
- ASIC 22-104MR RI Advice: https://asic.gov.au/about-asic/news-centre/find-a-media-release/2022-releases/22-104mr-court-finds-ri-advice-failed-to-adequately-manage-cybersecurity-risks/
- ASIC 26-092MR cyber uplift and AI (8 May 2026): https://asic.gov.au/about-asic/news-centre/find-a-media-release/2026-releases/26-092mr-asic-calls-for-urgent-cyber-uplift-as-ai-accelerates-cyber-threats/
- ASIC Financial Advisers dataset (data.gov.au): https://www.data.gov.au/data/dataset/asic-financial-adviser
- ASIC AFS Authorised Representative dataset: https://data.gov.au/data/dataset/asic-afs-authorised-representative
- ASIC Professional registers search: https://www.asic.gov.au/online-services/search-asic-registers/professional-registers/
- ATO, CGT discount: https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/cgt-discount
- ATO, Capital gains tax reform: https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/capital-gains-tax-reform
- ATO, SMSF capital gains (one-third discount): https://ato.gov.au/Super/Self-managed-super-funds/Tax-on-income/Capital-gains
- ATO, CGT events: https://www.ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/cgt-events
- ATO, Summary of CGT events (CGT guide 2026): https://www.ato.gov.au/forms-and-instructions/capital-gains-tax-guide-2026/appendixes/appendix-1-summary-of-cgt-events
- ATO, Wash sales (TR 2008/1): https://www.ato.gov.au/media-centre/wash-sales-the-ato-is-cleaning-up-dirty-laundry ; ruling: https://www.ato.gov.au/law/view/pdf/pbr/tr2008-001.pdf
- ITAA 1997 (Federal Register of Legislation; s104-10, s115-100 not fetched in full): https://www.legislation.gov.au/C2004A05138/latest/text
- Baker McKenzie, Australia: major changes to CGT and negative gearing (Jul 2026): https://www.bakermckenzie.com/en/insight/publications/2026/07/australia-major-changes-to-cgt-and-negative-gearing
- King & Wood Mallesons, ASIC and APRA call to action on AI (APRA letter 30 Apr 2026): https://www.mallesons.com/au/en/insights/latest-thinking/asic-and-apra-issue-call-to-action-on-artificial-intelligence.html

**Platforms and managed account providers**
- HUB24 A Practice Guide to Managed Portfolios (Jun 2026): https://www.hub24.com.au/wp-content/uploads/2026/06/HUB24-A-Practice-Guide-to-Managed-Portfolios.pdf
- HUB24 Tax optimisation with managed portfolios: https://hub24.com.au/lessons/tax-optimisation-with-managed-portfolios
- HUB24 Managed portfolios and managed funds: https://www.hub24.com.au/lessons/managed-portfolios-and-managed-funds/
- Praemium tax optimisation: https://praemium.com/platform/tax-optimisation
- Netwealth managed account transition guide: https://www.netwealth.com.au/web/media/382131/netwealth-managed-account-transition-guide_final.pdf
- Netwealth managed account functionality updates: https://www.netwealth.com.au/web/resources/insights/managed-account-functionality-updates/
- Netwealth product updates (Nova, Research Hub AI): https://www.netwealth.com.au/web/info/product-updates
- Netwealth to acquire Paradino (ASX, 15 Sept 2026): https://announcements.asx.com.au/asxpdf/20260915/pdf/07430hlk436l3r.pdf
- Expand model portfolio transfers: https://myexpand.com.au/news-education/model-portfolio-transfers
- Macquarie asset transfer types and timeframes: https://www.macquarie.com.au/help/advisers/asset-transfers/transferring-assets-in-and-out/understanding-asset-transfers-and-timeframes.html
- BT managed accounts playbook: https://www.bt.com.au/professional/solutions/managed-accounts/playbook.html
- Lonsec, Beyond the portfolio: governance and implementation (2 Sept 2026): https://www.lonsec.com.au/2026/09/02/beyond-the-portfolio-governance-and-implementation-as-competitive-differentiators/
- Lonsec, Looking beyond returns (9 Sept 2026): https://www.lonsec.com.au/2026/09/09/looking-beyond-returns-a-framework-for-assessing-managed-accounts/
- Iress Xplan AI (FF News, 16 Nov 2026): https://ffnews.com/news/iress-unveils-new-ai-enabled-capabilities-in-xplan-to-help-advisers-deliver-advi-f9f52dfc
- Iress/Signal AI adoption research (IT Brief, 15 Oct 2026): https://itbrief.com.au/story/ai-adoption-in-advice-sector-still-stuck-at-pilot-stage
- Morningstar AI assistant press release (Business Wire, 9 Mar 2026; not fetched): https://www.businesswire.com/news/home/20260309307944/en/Morningstar-Introduces-AI-Assistant-Built-into-the-Advisor-Workflow/
- Money Management, How are advice platforms integrating AI (Nov 2024): https://www.moneymanagement.com.au/news/financial-planning/how-are-advice-platforms-integrating-ai
- Money Management, IMAP Model Portfolio Data Standard (Jun 2019): https://www.moneymanagement.com.au/news/people-products/imap-creates-model-portfolio-data-standard

**Onboarding platforms (outside wealth)**
- nCino commercial onboarding: https://www.ncino.com/commercial-onboarding-and-account-opening
- nCino blog citing Celent 2025: https://www.ncino.com/blog/how-to-transform-commercial-onboarding-from-a-cost-center-to-your-competitive-advantage
- Fenergo client onboarding: https://www.fenergo.com/client-onboarding
- Fenergo survey release (7 Oct 2025): https://www.fenergo.com/newsroom/global-financial-institutions-struggle-with-rising-client-losses-and-compliance-costs-as-ai-adoption-increases-fenergo
- Salesforce FSC customer onboarding (Trailhead): https://trailhead.salesforce.com/content/learn/modules/customer-onboarding-in-financial-services-cloud/get-started-with-customer-onboarding
- Salesforce digital client onboarding: https://www.salesforce.com/financial-services/digital-client-onboarding/
- Moxo client portal: https://moxo.com/client-portal
- Moxo onboarding KPIs: https://www.moxo.com/blog/onboarding-metrics-94ush
- Rocketlane SupportLogic case: https://rocketlane.com/customers/how-supportlogic-accelerated-their-time-to-value-by-60-by-moving-from-guidecx-to-rocketlane
- DocuSign Forrester TEI (Australia): https://www.docusign.com/en-au/resources/guides/the-total-economic-impact-of-docusign-australia
- DiligenceVault: https://faq.diligencevault.com/hc/en-us/articles/360056548994-About-DiligenceVault

**Due diligence standards**
- ASFA Operational Due Diligence Guidance Note (May 2026): https://www.superannuation.asn.au/wp-content/uploads/2026/05/Operational-Due-Diligence-Guidance-Note_FINAL.pdf
- FSC/AIST due diligence questionnaire (InvestorDaily): https://www.investordaily.com.au/superannuation/42996-fsc-partners-with-aist-to-release-due-diligence-tools
- FSC GN37 ODD questionnaire template (file link; not opened): https://www.fsc.org.au/resources-category/guidance-note/2140-gn37-operational-due-diligence-questionnaire-template-word/file
- AIMA DDQs: https://www.aima.org/sound-practices/due-diligence-questionnaires.html

**Forecasting and capacity**
- Microsoft Learn, forecast categories: https://learn.microsoft.com/en-us/dynamics365/sales/capture-forecast-category-opportunity
- Microsoft Learn, predictive forecasting: https://learn.microsoft.com/en-us/dynamics365/sales/analyze-revenue-outcome-using-predictive-forecasting
- Databox, calculate win probability by stage: https://databox.com/how-to/calculate-accurate-win-probability
- Gartner press release (12 Feb 2020): https://www.gartner.com/en/newsroom/press-releases/2020-02-12-gartner-says-less-than-50--of-sales-leaders-and-selle
- Little & Graves, "Little's Law" (2008): https://www.ic.unicamp.br/~nfonseca/MO648/doc/Little%27s%20Law-Published.pdf

**Limitations.**
- Not fetched or not readable: the full text of ITAA 1997 s104-10 and s115-100; FSC GN37 template contents; the Morningstar AI release; contents of the HUB24 migration tracker; and any IMAP member-only guidance.
- Dynamics 365 business process flow stage-duration fields were not confirmed in Microsoft docs **[unverified]**.
- The CGT reform's apportionment method and the discretionary-trust measures are not final.
