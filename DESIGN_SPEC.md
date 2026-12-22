# Group Onboarding Engine — design spec (single source of truth)

Prepared for Travis Grant, Principal & State Manager QLD/WA, Marsh Investments Wealth Distribution.
Audience: Luke Fitzgerald (Head of Wealth Management Pacific), then Marsh executive group.
Status: DRAFT for discussion — internal, commercially sensitive. Dated 14 December 2026.
Livery: Marsh Investments (navy 000F47, bright blue 0B4BFF, mid blue 82BAFF, pale blue CEECFF, amber FFBF00, grey 7B7974; headings Georgia Pro Light / Georgia, body Arial; Australian spelling). Zero-hallucination standard: only use the figures below; anything not stated by Travis is labelled "to be baselined" or "illustrative".

## 1. The proposition (one sentence)
Turn onboarding from a state-by-state, paper-based process into one AI-assisted, group-wide "front door" that gets new mandates from "yes" to first funded dollar faster, at lower cost per onboarding, without adding headcount — and make the Group Onboarding role the owner of that engine, measured on revenue, not tickets.

## 2. Why now (stated facts + cited external evidence)
Business economics (Travis, Nov 2026):
- ~$60m net margin revenue on ~$17b total AUM.
- Legacy back book (Advance and former BT funds/SMA) ~$3.6b at ~40bps, running off ~20% p.a.
- Bespoke SMA ~$7b at only ~10bps. Pipeline conversion can't currently offset the run-off.
- Marsh value proposition is primarily paper-based, no dedicated portal, client experience tech not market leading (Travis's platform threat paper).
Derived (arithmetic on stated figures, label as derived):
- Back book run-off: $3.6b x 20% = ~$720m p.a. at ~40bps = ~$2.9m revenue p.a. lost.
- To replace that at bespoke ~10bps needs ~$2.9b of new bespoke SMA FUM a year — i.e. four times as many dollars as are running off. Speed and capacity of onboarding is therefore the binding constraint.
- Cost of delay: every $100m of bespoke SMA at 10bps = $100k p.a. = ~$8.3k revenue per month. A $600m mandate = ~$50k revenue per month of delay.
Live pipeline examples (stated):
- Finlinx Wealth (Mackay): bespoke SMA, ~$600m FUA; execution slipped from 2026, onboarding now from Feb 2027. At ~10bps that slip costs ~$50k revenue per month.
- Oxlade Financial (Brisbane): ~$500m bespoke SMA via MDA; conversion expected late H2 2027.
- WP Invest / Chesterfields: SMA change of investment manager to Marsh, then transition to newly approved model portfolios; run from an automated Excel Gantt with critical path. Bruce Maloney's pipeline up to $1.5bn; typical practices $250–300m bespoke potential.
- Futuro / Insight / PictureWealth / Capstone: wholesale IMA (Marsh Private Portfolios) distribution agreement — licensees requesting it since June 2026; intended as the template for other groups.
External evidence (cite):
- BCG (2026): financial planning, portfolio management and compliance automation are the largest cost pools and clearest near-term AI applications; AI separates standardised, repeatable models from trust-based ones. https://www.bcg.com/publications/2026/ai-and-the-future-economics-of-wealth-management
- Finura (via Professional Planner, Jan 2026): platform + managed account provider "product power couple" offering turnkey solutions — a new form of vertical integration that competes with licensee services; HUB24 and Netwealth positioned to "own the adviser desktop". https://www.professionalplanner.com.au/2026/01/platform-oligopoly-predicted-for-hub24-and-netwealth/
- HUB24 and Netwealth together ~80% of net flows (industry analysis, early 2026). https://kalkine.com.au/news/financial/hub24-asxhub-the-wealth-platform-stock-investors-keep-chasing
- IBM Cost of a Data Breach 2026: 1 in 4 malicious breaches AI-enabled, up 56%. https://www.adaptivesecurity.com/blog/how-to-prevent-ai-powered-cyberattacks
- AICD/UTS HTI Director's Guide to AI Governance v2 (29 June 2026); ASIC has flagged governance gaps in licensee AI use. https://www.gtlaw.com.au/insights/boardroom-brief-week-commencing-6-july-2026

## 3. The engine — seven stages, AI assist, human gate
| # | Stage | What happens | AI does the heavy lifting | Human gate (named owner) |
|---|---|---|---|---|
| 1 | Intake & qualify | Capture opportunity: adviser group, licensee, mandate type (SMA / MDA / IMA / wholesale IMA), FUA, platform, target go-live | Extracts the brief from emails, notes and meeting minutes into a structured record; sizes revenue (FUA x bps) | Qualify: go / no-go (Group Onboarding lead) |
| 2 | Due diligence | AFSL / AR checks, conflicts, adviser capability, cyber and data posture, platform fit | Pre-fills DD pack from public registers and prior files; flags gaps and red flags | DD sign-off (Risk & Compliance) |
| 3 | Commercials & contracts | Term sheet, distribution agreement, SOW / SLA, IMA or contractor agreement, fee schedule | Compares drafts to the Marsh clause playbook (e.g. 12-month termination notice, for-cause triggers: insolvency, fraud, negligence, compliance breach; fee basis; SLA service levels); produces a redline summary for Legal | Legal sign-off (Legal) and commercial approval |
| 4 | Investment design | SAA, model construction, manager selection, IAC terms of reference | Drafts model specification and IAC pack from the approved mandate; reconciles holdings | Investment approval (Investments / IAC) |
| 5 | Platform & RE setup | Model codes and menu on HUB24, Netwealth, Expand, Macquarie, BT Panorama etc.; RE/PDS updates; data feeds | Generates platform set-up files and checks them against the approved model; tracks platform tickets | Platform confirmation (Operations) |
| 6 | Transition & go-live | Transition plan, CGT-aware sequencing, adviser and client comms, first trades | Auto-builds the project plan backwards from the go-live date with critical path (as Travis's Chesterfields Gantt does today); drafts comms | Go-live sign-off (Group Onboarding lead) |
| 7 | First 90 days | IAC cadence, monthly portfolio updates, service review, referral plays (e.g. MASA) | Drafts monthly updates and IAC minutes; flags early churn signals | 90-day review (relationship owner) |

Design principles: one front door for the whole group; AI drafts, humans decide (every gate has a named owner and audit trail); templates over bespoke paperwork; measure everything from day one; reuse — every agreement becomes a template (Futuro agreement as the IMA template).

## 4. Scorecard (targets are hypotheses until baselined in Q1 2027)
- Time to first dollar: days from signed mandate to first funded FUM. Baseline: to be measured on Finlinx and Chesterfields. Target: halve it.
- Revenue-at-risk from delay: FUA x bps / 12 per month of slippage (live in the beta).
- Cost per onboarding: hours across Distribution, Legal, Investments, Ops. Target: down 40%.
- Concurrent mandates per onboarding FTE. Target: double.
- Stick rate: share of onboarded FUM still with Marsh at 12 months.
- Gate cycle time: days each mandate waits at each human gate.

## 5. Roadmap
- Phase 0 — Baseline & pilot (Q1 2027): measure current cycle times; run Finlinx (Feb 2027) and Chesterfields through the beta; clause playbook v1.
- Phase 1 — Playbooks & AI assists (Q2 2027): templates for SMA, MDA, IMA, wholesale IMA; AI intake and contract check in use; Futuro agreement as IMA template.
- Phase 2 — Group roll-out (H2 2027): aligns with the proposed Group Onboarding role; all states; Oxlade (~$500m via MDA) onboarded through the engine.
- Phase 3 — Integrate (2028): platform and CRM data feeds, client portal, live dashboards; addresses the "paper-based, no portal" gap.

## 6. Risks & governance
- AI governance: human-in-the-loop at every gate; no AI output goes to a client or counterparty without human review; audit trail; aligned to AICD/HTI Director's Guide to AI Governance v2 and ASIC's focus on licensee AI governance.
- Data & cyber: client data stays in approved enterprise tools; AI-enabled attacks are rising (IBM 2026), so verification of payment and identity steps is mandatory; no client data in public AI tools.
- Change & adoption: Legal, Investments and Ops must co-own their gates; start with two pilots, not a big-bang.
- Platform dependency: platforms are also competitors; keep model IP and client relationship data in Marsh systems.

## 7. The role ask (what makes Group Onboarding strategic, not administrative)
1. Group-wide mandate across Wealth Distribution, Investments and MIAL onboarding — owner, not coordinator.
2. Commercial metrics: measured on time to first dollar and revenue onboarded, not tickets closed.
3. Decision rights and a modest tooling budget for the engine (enterprise AI, workflow, data).
4. Reporting line to Luke (or above); seat at the table when platform partnerships are set.
5. Pilot approval now: run Finlinx and Chesterfields through the beta in Q1 2027 and report back with a baseline.

## 8. The beta (built)
Interactive web app "Onboarding engine (beta)": pipeline across the seven stages; each mandate with gate checklists, an auto-built backward plan with critical path, revenue-at-risk per month of delay; AI intake (paste an email → structured mandate) and AI contract check against the clause playbook; scorecard. Seed records use only stated facts; stage progress shown in the beta is for demonstration.

## 9. Architecture and data model (added after review)
### System architecture (three layers)
- Sources: adviser emails and meeting notes; CRM (system to be confirmed); ASIC professional registers (AFSL / AR checks); platform and RE portals (HUB24, Netwealth, Expand, Macquarie, BT Panorama); document store (agreements, DD packs); investment systems (model portfolios, IAC packs).
- Engine: (1) AI intake — unstructured text to a structured Mandate record, human-reviewed; (2) Workflow and gates — seven stages, checklists, named approvers, audit trail; (3) Plan engine — backward scheduling from target go-live, parallel commercials and investment design, critical path and float, slippage and revenue at risk; (4) AI clause review — drafts checked against the playbook, redline summary for Legal; (5) Audit and evidence — every AI suggestion and human decision logged.
- Outputs: command-centre dashboard for Luke and the executive; platform set-up files; IAC packs and monthly portfolio updates; adviser and client communications; management information on time to first dollar.
- Integration path: Phase 0–1 manual upload and email-in; Phase 2 document-store and CRM integration; Phase 3 platform data feeds / APIs where platforms offer them.
### Data model (core entities)
- AdviserGroup (id, name, location, principal, licenseeId, fuaM, relationshipOwnerId)
- Licensee (id, name, afslStatus, structure: own AFSL / AR of another licensee)
- Mandate (id, adviserGroupId, type: Bespoke SMA | Bespoke SMA via MDA | Off-the-shelf SMA | IMA | Wholesale IMA, fuaM, marginBps, platformId, targetGoLive, projectedGoLive, currentStage, ownerId) — revenue = fuaM x marginBps; revenue at risk = revenue / 12 per month of slippage
- Platform (id, name, responsibleEntity, integrationMode: manual | file | API)
- StageInstance (mandateId, stage 1–7, plannedStart, plannedEnd, actualStart, actualEnd, floatWeeks, onCriticalPath)
- GateApproval (mandateId, stage, approverRole, approverId, decision: approved | returned, at, evidenceDocumentIds)
- Document (id, mandateId, kind, status: not started | drafting | with Legal | complete | executed, version, ownerId, location)
- PlaybookRule (id, clause, standard, source) and ClauseCheck (documentId, ruleId, result: met | not met | unclear, quote, reviewerId)
- ModelPortfolio (id, mandateId, name, approvedAt, platformCode)
- AuditEvent (id, mandateId, at, actorId, action, detail, aiAssisted: yes/no)
Relationships: AdviserGroup 1–n Mandate; Licensee 1–n AdviserGroup; Mandate 1–7 StageInstance; StageInstance 1–1 GateApproval; Mandate 1–n Document; Document 1–n ClauseCheck; PlaybookRule 1–n ClauseCheck; Mandate 1–n ModelPortfolio; Platform 1–n Mandate; Mandate 1–n AuditEvent.
### Data governance
Client personal information stays in approved enterprise systems; the engine holds mandate and process data, not client-level holdings, until Phase 3. AI outputs are flagged aiAssisted in the audit log and never sent externally without human approval.

## 10. Portal, B2B connectivity and APIs (added at Travis's request, 14 Dec 2026)
Why it is not a spreadsheet: one live record shared by Marsh and its partners with role-based views; workflow with named gate approvals and an audit trail; AI on intake and contracts; and system-to-system connectivity (CRM, platforms, RE) through APIs and events.
### Portal — two audiences, one record
- Internal (Marsh): full view — command centre, commercials (FUA, margin, revenue, cost of delay), gates, documents, contract review, integrations, audit.
- External (adviser / partner portal, e.g. Bruce Maloney at WP Invest for Chesterfields): sees only their own mandates; progress through the seven stages in plain language; expected go-live; "what we need from you" (documents and actions outstanding on their side); milestones; integration progress (platform set-up, data feeds); their Marsh contact. Never sees margin, revenue, internal notes or other partners.
- Identity and access (production): Microsoft Entra ID with B2B guest access for partners; row-level security by partner; every partner view logged.
### Systems the engine connects to
- MPOWER CRM — Marsh's badged and customised Microsoft 365 / Dynamics 365 CRM (system of record for relationships and opportunities). Two-way: opportunity and account data in; onboarding stage, projected go-live, gate approvals and revenue sizing written back. Via the Dataverse Web API (OData REST) and Power Automate; Dataverse field names in the beta are illustrative.
- Platforms (HUB24, Netwealth, Expand, Macquarie, BT Panorama): model portfolio set-up, menu inclusion, holdings and data feeds — API where the platform offers one, otherwise secure file exchange (CSV over SFTP); status tracked per mandate.
- Responsible entity (MIAL / platform RE): PDS / menu approvals and RE sign-offs tracked as integration tasks.
- Document store (SharePoint / M365): agreements, DD packs, executed versions linked to Document records.
- ASIC professional registers: AFSL / AR checks at due diligence.
### Engine API (proposed v1, REST + JSON, OAuth 2.0 client credentials via Entra ID)
- GET /v1/mandates — list (filter by partner, stage, status)
- GET /v1/mandates/{id} — full record (internal scope)
- GET /v1/mandates/{id}/status — partner-safe progress summary (portal scope)
- GET /v1/mandates/{id}/plan — stage dates, critical path, projected go-live
- POST /v1/mandates — create from intake
- POST /v1/mandates/{id}/gates/{stage}/approve — approve a gate (approver scope)
- PATCH /v1/mandates/{id}/documents/{kind} — update document status
- PUT /v1/mandates/{id}/integrations/{system} — update an integration status (used by platform / RE connectors)
- POST /v1/crm/sync/{id} — push to MPOWER CRM
Events (webhooks to subscribers such as MPOWER CRM via Power Automate, the portal and email): mandate.created, gate.approved, gate.returned, document.status_changed, plan.slipped, integration.status_changed, mandate.live.
An OpenAPI 3.0 specification of the v1 API ships with the beta (openapi.json).
### In the beta
Internal / partner portal switch (a preview of the partner view; real partner access is enforced by Entra ID in production); per-mandate Integrations tab with MPOWER CRM, platform, RE, data feed and document store status and the CRM payload; an Integrations hub across all mandates; an API page with the endpoint and event catalogue and a live console that runs those calls against the engine's own data.

## 11. Model design collaboration in the portal (added at Travis's request, 14 Dec 2026)
Need: modelling portfolios is a large part of onboarding. Iterations must be shared with the adviser as they are completed, and advisers must be able to comment, give insights and feedback on the model design, and approve it.
### Options considered
- A. Email with PDF/Excel attachments — easy, but versions get lost, feedback is scattered across inboxes, no audit trail, nothing links feedback to a version.
- B. SharePoint / Teams shared folder with Office comments — good for documents, but per-client guest access is administrative overhead, comments are unstructured and not tied to asset classes or versions, and approvals aren't captured.
- C. Model room inside the engine's partner portal (RECOMMENDED) — each model version stored as structured data (asset class, weight, range) plus the model pack PDF in SharePoint; side-by-side comparison with the previous version; threaded feedback tied to a version and optionally an asset class; feedback typed as comment, change request or approval; adviser approval is an explicit, logged action; events notify the investment team (Teams / email) and log an activity on the MPOWER CRM account.
- D. Platform-side model tools — platform-owned and the platforms are also competitors; keeps Marsh's model IP and adviser feedback on someone else's system.
### How C is facilitated
- Publishing: the investment team publishes a version from the engine, or automatically from its modelling tool through POST /v1/models/{modelId}/versions (structured weights + pack link).
- Feedback: advisers comment in the portal (Entra ID guest sign-in); comments stored per version, per asset class; Marsh replies in the same thread.
- AI assist: summarises adviser feedback across a version into themes and change requests for the investment team; the summary is logged as AI-assisted.
- Events: model.version_published, model.feedback_received, model.approved → Teams/email, MPOWER CRM activity, partner portal.
- API additions: GET /v1/mandates/{id}/models; POST /v1/models/{modelId}/versions; GET and POST /v1/models/{modelId}/versions/{v}/comments; POST /v1/models/{modelId}/versions/{v}/approve.
- Data model additions: ModelVersion (modelId, version, status: draft | shared | adviser approved | superseded, publishedAt, allocations[], packLocation, note); ModelComment (id, modelId, version, assetClass?, kind: comment | change request | approval, side: Marsh | partner, authorId, at, text).
### In the beta
Models tab per mandate (internal) and a Model design section in the partner portal: version history, allocation table with change versus previous version, feedback thread with comment / change request / approve, publish a new version, and an AI feedback summary. Allocations in the beta are illustrative, not Marsh model portfolios.

## 12. Rebalancing and trade visibility after go-live (added at Travis's request, 14 Dec 2026)
Gap: once models are built there is no way to see how trades flow or how rebalancing happens. The engine extends past go-live into a Rebalancing and trades view, for Marsh and (read-only) for the partner.
- Drift monitor: model target weight vs actual weight by asset class, with tolerance bands (e.g. ±2 percentage points); breaches flagged and an event drift.breached raised.
- Rebalance proposal: when a band is breached (or a new model version is approved), the engine produces a trade list back to target — buy/sell by asset class, dollar amounts from FUA, turnover, estimated trading cost (bps assumption), with a CGT-awareness flag for taxable accounts.
- Trade lifecycle: Proposed → Approved (Investments) → Sent to platform → Executed → Settled, each step timestamped and logged; the partner sees the status, not the commercials.
- How "real time" works in practice: platforms execute SMA model changes across client accounts. Where a platform offers APIs or event notifications, executions and holdings arrive near-real-time; otherwise they arrive in daily holdings and transaction files. The engine shows the feed's freshness either way. Production would use the platforms' own interfaces, agreed platform by platform.
- API additions: GET /v1/mandates/{id}/drift; POST /v1/mandates/{id}/rebalances; GET /v1/rebalances/{id}; POST /v1/platform/trade-confirmations (platform callback). Events: drift.breached, rebalance.proposed, rebalance.approved, trade.executed, trade.settled.
- Data model additions: HoldingSnapshot (mandateId, asAt, source, weights by asset class); RebalanceBatch (id, mandateId, trigger: drift | model change, status, proposedAt, approvedBy, lines[]); TradeLine (batchId, assetClass, side, amount, executedAt, platformRef).
- In the beta: a Rebalancing tab per mandate and a section in the partner portal — drift against tolerance bands, a "simulate market move" control, rebalance trade-list generation with turnover and cost, and a trade lifecycle driven by simulated platform confirmations. Holdings and trades in the beta are simulated.

## 13. Benchmark overlay for advisers (added at Travis's request, 14 Dec 2026)
- Default benchmark: CPI + x% p.a. objective (x selectable, e.g. 2 / 3 / 4%), the standard objective for Australian diversified portfolios.
- One-click overlays an adviser (or Marsh) can switch on: Composite (the model's SAA weights applied to asset-class indices); S&P/ASX 200 Accumulation; MSCI ACWI ex Australia (AUD); S&P 500 (AUD) — S&P Dow Jones Indices; Bloomberg AusBond Composite 0+ Yr; Bloomberg Global Aggregate (AUD hedged).
- Shows growth of $100, 1-year and 3-year annualised returns, volatility and excess return against each chosen benchmark; the adviser's choice is saved against the mandate.
- Data sourcing: production uses licensed index data from the vendor (MSCI, S&P DJI, Bloomberg) via Marsh's market data feed; showing index data to external advisers in a portal usually needs a redistribution / display licence — confirm with Marsh's data licensing before launch. CPI from the ABS.
- API additions: GET /v1/benchmarks; GET /v1/mandates/{id}/performance?benchmarks=cpi_plus_3,asx200,... ; PUT /v1/mandates/{id}/benchmarks (saves the adviser's selection).
- In the beta: index and portfolio paths are simulated (seeded) and CPI is assumed at 2.5% p.a. for illustration; no real index data is shown.

## 14. Build options and business case (round 2, 19 Dec 2026)
Three options compared in the beta's "The case" page and in BUILD_OPTIONS.md: A extend MPOWER (Power Platform, Power Pages portal); B buy a vendor onboarding portal; C build on the prototype (Azure). Indicative build cost incl. 20% contingency: $498k / $254k / $617k; running $70k / $119k / $101k a year; revenue gained once running $427k / $320k / $533k a year (Forecast defaults, share delivered 80/60/100%); all pay back by end 2028 on a Feb 2027 start. Recommended framing: hybrid (MPOWER system of record + engine for calculations and portal). All figures are hypotheses; vendor price is a placeholder until quoted.

## 15. Adviser experience (round 3, 23 Dec 2026)
Partner portal tabs: Overview, Portfolio, Performance, Updates, Documents. Commentary is co-branded, generated from model data and released only after internal approval. Change notices are an immutable, numbered archive derived from model versions and rebalances. The document vault groups everything shared. Performance follows ASIC RG 234 (June 2026): standard 1/3/5-year periods with equal prominence, the past-performance warning beside the figures, simulated figures labelled and kept separate from actual returns, fair comparisons with differences disclosed, end date shown and staleness flagged after three months. Accessibility target WCAG 2.1 AA (axe-core clean in the beta).
