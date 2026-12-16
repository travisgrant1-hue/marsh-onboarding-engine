# Marsh Investments — Group Onboarding Engine

Working repository for Travis Grant's Group Onboarding Engine proposal (draft for discussion; internal and commercially sensitive).

| Folder / file | What it is |
|---|---|
| `engine-api/` | The engine as a deployable API service: MPOWER (Dynamics 365) connector, tests, Azure deployment, vetting pack for Marsh IT. Start with `engine-api/README.md`. |
| `beta/` | Source of the browser beta (single-page app). The same page is served by the engine API as its dashboard (`engine-api/scripts/sync_web.sh` copies it). |
| `build_deck.js` | Generates the PowerPoint deck for Luke Fitzgerald (Marsh livery). |
| `DESIGN_SPEC.md` | Design spec: the single source of truth for the paper, deck and build. |
| `COMPETITOR_RESEARCH.md`, `FEATURE_RESEARCH.md` | Sourced research behind the design. |
| `BACKLOG.md` | Work plan and change log to 11 January 2027. |

Simulated data in the beta is labelled as such; figures in the paper and deck are traced to sources.
