# DCIT 24 Information Management: Volunteer Task Queue

- **Course**: DCIT 24 - Information Management (Academic Year 2026-2027)
- **Institution**: Department of Information Technology, Cavite State University (CvSU) - Main Campus
- **Project**: Enterprise Information Management System (EIMS) - Multi-Tenant Restaurant ERP & Reservation Engine
- **Target Roster**: 8 Members (1 Project Lead / Kernel Architect + 7 Dedicated Teammates)
- **Queue Model**: Kanban / Volunteer Pull Model (Self-Assigned Broad Tasks)
- **Status**: ENGINEERING COMPLETE — remaining tickets cover presentation, QA, polish, multimedia & documentation deliverables only
- **Engineering Baseline**: `just test` green (41 integration + 82 hardening assertions, sabotage/chaos/lint/screenshot suites), 22-table dual-driver schema, ~940-page XeLaTeX monograph at `paper/main.pdf`, Mermaid ERD at `paper/figures/fig_erd_full.pdf`
- **Companion Documents**: [Project README](../README.md) | [Team Onboarding Guide & Developer Handbook](TEAM-ONBOARDING-GUIDE.md) | [Team Technical Allocation](TEAM-ALLOCATION.md) | [Department Role Backlog](TEAM-ALLOCATION-TASKS.md) | [Evaluator Demonstration Runbook](DEMO-RUNBOOK.md)

---

## 1. How This Queue Works (Volunteer Onboarding Rules)

Welcome to the active project queue for EIMS. For complete beginner-friendly onboarding, developer workflow guidelines, atomic commit practices, and our official Facebook Messenger ticket claiming rules, consult the **[Team Onboarding Guide & Developer Handbook](TEAM-ONBOARDING-GUIDE.md)** before picking your first ticket.

The remaining deliverables represent the critical human, multimedia, quality assurance, cultural curation, user documentation, and oral defense elements required for a 100% score under the Cavite State University DCIT 24 evaluation rubric.

Every ticket in this backlog is **broad by design**: each one describes an outcome and its acceptance criteria, not a script. You decide how to get there — the ticket only defines what "done" looks like. Completing these tasks requires zero modification to core algorithmic PHP engines.

### 1.1 Five Golden Rules of the Queue

1. **One Ticket at a Time (WIP Limit = 1)**: Every member may claim exactly one ticket at any given moment. Do not hoard multiple tickets. When you begin work, edit this document and update `[ ] Unassigned (Volunteer)` to `[x] @YourName (In Progress)`.
2. **Read the Goal, Not a Script**: Each card states the outcome, scope areas, and Definition of Done. Plan your own approach — ask the team or your AI agent (`docs/AI-BRIEFING.md`) if you're unsure where to start.
3. **Fulfill the Definition of Done (DoD)**: Before declaring a ticket complete, verify that every checkbox under its Definition of Done has been satisfied and that the artifact exists at the specified deliverable path.
4. **Mark as Complete and Hand Off**: Once your deliverable is verified, update your ticket marker to `[x] @YourName (Complete - YYYY-MM-DD)` and notify the team chat.
5. **Protect Kernel Code**: Do not modify files in `src/app/Core/`, `src/app/autoload.php`, `dev/tests/`, or database migrations unless a ticket explicitly provides a localized SQL seed script.

---

## 2. Master Progress Dashboard (24 Broad Tickets)

| ID | Title | Epic | Est. Time | Difficulty | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TSK-01** | Presentation Script — All Segments, All Voices | Epic 1: Video | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-02** | Demo Video Recording — Full Walkthrough Capture | Epic 1: Video | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-03** | Video Post-Production — Audio, Captions, Assembly & Upload | Epic 1: Video | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-04** | Academic Slide Deck — Design, Content & Speaker Notes | Epic 2: Slides | 4.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-05** | Menu Copywriting & Pricing — Both Demo Restaurants | Epic 3: Data | 3.0 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-06** | Food Photography — Sourcing & Optimization | Epic 3: Data | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-07** | Synthetic Diners, Reviews & Reservation Seed Data | Epic 3: Data | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-08** | Automated QA — Full Test Matrix Execution & Triage | Epic 4: Smoke & Auto QA | 2.5 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-09** | Smoke Testing — Critical User Journey Verification | Epic 4: Smoke & Auto QA | 2.5 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-10** | Regression & Edge-Case Hardening Pass | Epic 4: Smoke & Auto QA | 3.0 hr | Hard | `[ ] Unassigned (Volunteer)` |
| **TSK-11** | Manual QA — Desktop Browsers | Epic 5: Manual QA | 3.0 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-12** | Manual QA — Mobile & Tablet Viewports | Epic 5: Manual QA | 3.0 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-13** | Manual QA — XAMPP/Offline Installation Audit | Epic 5: Manual QA | 2.5 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-14** | UI Polish — Visual Consistency & Theme Refinement | Epic 6: UI/UX Polish | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-15** | UI Polish — Accessibility & Responsiveness | Epic 6: UI/UX Polish | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-16** | UI Polish — UX Copy, Empty States & Error Messages | Epic 6: UI/UX Polish | 2.5 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-17** | User Documentation — All Persona Guides | Epic 7: Docs | 4.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-18** | Evaluator Aids — Cheat Sheet, Glossary & Quick Reference | Epic 7: Docs | 2.5 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-19** | Monograph Proofread & Print-Ready Deliverable | Epic 7: Docs | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-20** | Defense Preparation — Q&A Bank & Demo Script | Epic 8: Defense | 3.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-21** | Rehearsal, Logistics & Hardware Readiness | Epic 8: Defense | 2.5 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-22** | Peer Evaluation & Contribution Documentation | Epic 8: Defense | 1.5 hr | Easy | `[ ] Unassigned (Volunteer)` |
| **TSK-23** | Final Integration Check — Everything Works Together | Epic 9: Integration | 2.0 hr | Medium | `[ ] Unassigned (Volunteer)` |
| **TSK-24** | Submission Packaging — Final Deliverables Assembly | Epic 9: Integration | 2.0 hr | Easy | `[ ] Unassigned (Volunteer)` |

---

## 3. Epic Backlog & Ticket Cards

```
================================================================================
EPIC 1: VIDEO PRESENTATION & MEDIA PRODUCTION (3 BROAD TICKETS)
================================================================================
Goal: Deliver an unlisted YouTube/Drive 10-15 minute demonstration video
satisfying the official DCIT 24 course rubric (100% individual member voice turns,
zero silent pauses, live UI click-throughs, and crisp audio leveling).
Reference: docs/DEMO-RUNBOOK.md for the canonical demo flow.
```

### TSK-01: Presentation Script — All Segments, All Voices
- **Epic**: 1 — Video | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Produce the complete spoken script for the demo video, covering every required segment with every team member having a voiced part.
- **Scope**: Introduction & course context; problem statement & objectives; architecture/stack rationale; database & concurrency design; SuperAdmin governance; restaurant ERP floor-plan demo; customer booking & waitlist demo; QA/sabotage defense; conclusion. Divide segments among members.
- **Definition of Done**:
  - [ ] Script files exist under `docs/media/scripts/` (one file per segment or a single master script).
  - [ ] Every one of the 8 members has at least one spoken segment (~2 min each).
  - [ ] Script beats align with `docs/DEMO-RUNBOOK.md` phases and include on-screen cues.
  - [ ] Read-aloud timing verified per segment.
- **Deliverable Path**: `docs/media/scripts/`

---

### TSK-02: Demo Video Recording — Full Walkthrough Capture
- **Epic**: 1 — Video | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Capture clean raw footage of the full application walkthrough and all member voice segments.
- **Scope**: OBS Studio 1080p60 screen capture of every demo phase; individual voice recordings per member; retakes for flubbed segments; organized raw footage files.
- **Definition of Done**:
  - [ ] Raw footage covers 100% of `docs/DEMO-RUNBOOK.md` phases with no missing screens.
  - [ ] Every member's voice segment is captured cleanly (minimal background noise).
  - [ ] Files are named/sequenced for the editor and stored under `dist/media/raw-footage/`.
- **Deliverable Path**: `dist/media/raw-footage/`

---

### TSK-03: Video Post-Production — Audio, Captions, Assembly & Upload
- **Epic**: 1 — Video | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Turn raw footage into the final polished 10-15 minute deliverable video.
- **Scope**: Audio leveling/normalization; background music curation (royalty-free, culturally appropriate); closed captions (.SRT); chapter markers; final assembly and export; upload to unlisted YouTube/Drive.
- **Definition of Done**:
  - [ ] Final video is 10-15 minutes, all voices audible and normalized.
  - [ ] `.SRT` captions exist and are synced.
  - [ ] Video is uploaded (unlisted) and the link is recorded in the team docs.
- **Deliverable Path**: `dist/media/final-demonstration.mp4` + shareable URL

---

```
================================================================================
EPIC 2: SLIDE DECK (1 BROAD TICKET)
================================================================================
```

### TSK-04: Academic Slide Deck — Design, Content & Speaker Notes
- **Epic**: 2 — Slides | **Est.**: 4.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Produce the complete defense slide deck used for both the video and the live presentation.
- **Scope**: CvSU Green & Gold template; title/roster/overview; problem & objectives; architecture & clean-room rationale; ERD/database design; feature walkthrough slides with UI callouts; testing/QA highlights; speaker notes for every slide.
- **Definition of Done**:
  - [ ] Deck exists as `.pptx` and exported `.pdf` under `docs/media/`.
  - [ ] Covers every major system area with real screenshots from the app.
  - [ ] Speaker notes are complete enough for any member to present any slide.
- **Deliverable Path**: `docs/media/defense-presentation.pptx` / `.pdf`

---

```
================================================================================
EPIC 3: DEMO CONTENT & DATA (3 BROAD TICKETS)
================================================================================
```

### TSK-05: Menu Copywriting & Pricing — Both Demo Restaurants
- **Epic**: 3 — Data | **Est.**: 3.0 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Write culturally rich, realistic menu content for the two seeded demo tenants (Hiraya Bistro — Filipino heritage; Katipunan Grill — street-food smokehouse).
- **Scope**: Full menus across categories (appetizers, ulam, desserts, drinks for Hiraya; inasal/BBQ, skewers, pulutan for Katipunan) with descriptions, prices, and 86-list-friendly items. Output as SQL seed rows or documented content for the DB seeder.
- **Definition of Done**:
  - [ ] Both restaurants have complete, priced menus (target ~20+ items each).
  - [ ] Content is culturally authentic and typo-free.
  - [ ] Deliverable can be applied as seed data without breaking schema constraints.
- **Deliverable Path**: `docs/media/menu-content.md` (+ optional seed SQL)

---

### TSK-06: Food Photography — Sourcing & Optimization
- **Epic**: 3 — Data | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Source and prepare dish photography for both demo restaurants' menus and marketing surfaces.
- **Scope**: ~45 high-res food images (WebP/optimized); consistent plating/style; rights-safe sourcing (own photos, stock with license, or AI-generated disclosed); organized per-restaurant folders.
- **Definition of Done**:
  - [ ] Every menu category has representative imagery.
  - [ ] Images are optimized (<200KB each) and committed under `src/public/assets/img/food/` or documented external path.
  - [ ] License/source notes recorded.
- **Deliverable Path**: `src/public/assets/img/food/` + `docs/media/photo-sources.md`

---

### TSK-07: Synthetic Diners, Reviews & Reservation Seed Data
- **Epic**: 3 — Data | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Populate the demo tenants with believable customers, reviews, and reservation history so every screen looks alive during demos and QA.
- **Scope**: ~50 Filipino customer profiles; ~40 5-star/4-star reviews; ~100 historical reservation rows across varied statuses (completed, no-show, cancelled); waitlist entries; loyalty point balances.
- **Definition of Done**:
  - [ ] Seed script/SQL produces the data on a fresh `just seed` run.
  - [ ] Data passes dual-driver (MySQL + SQLite) compatibility.
  - [ ] No real personal data — all synthetic (DPA 2012 compliant).
- **Deliverable Path**: `src/database/seeds/` (new numbered seed file) or `docs/media/seed-data.sql`

---

```
================================================================================
EPIC 4: SMOKE TESTING & AUTOMATED QA (3 BROAD TICKETS) — NEW FOCUS
================================================================================
Goal: Prove the system actually works end-to-end, not just unit-by-unit.
```

### TSK-08: Automated QA — Full Test Matrix Execution & Triage
- **Epic**: 4 — Smoke & Auto QA | **Est.**: 2.5 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Execute the entire automated verification surface and produce a triaged results report.
- **Scope**: `just doctor`, `just lint`, `just test-unit`, `just test-integration`, `just test-hardening`, `just test-concurrency`, `just test-sabotage`, `just test-chaos`, `just test-smoke`, `just test-e2e`, `just check-links`, `just test-static`. Record pass/fail per suite; file/fix any regressions found.
- **Definition of Done**:
  - [ ] Every `just` verification recipe has been run and its result recorded.
  - [ ] Any failure is either fixed (with verification) or documented with root cause.
  - [ ] Results report written to `docs/dev/audit/qa-matrix-report.md`.
- **Deliverable Path**: `docs/dev/audit/qa-matrix-report.md`

---

### TSK-09: Smoke Testing — Critical User Journey Verification
- **Epic**: 4 — Smoke & Auto QA | **Est.**: 2.5 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Manually (or scripted) smoke-test every critical user journey against a running stack and confirm each completes end-to-end.
- **Scope**: Guest → discover restaurant → view menu → book reservation → receive confirmation → check in; waitlist join → position tracking → seat; customer login → dashboard → deposit/loyalty views; admin login → dashboard → create restaurant → zones → tables → menu → staff invite; superadmin → org provisioning → feature flags → audit logs; logout/session expiry; `/health` endpoint.
- **Definition of Done**:
  - [ ] Every journey above is executed and its outcome recorded (pass/fail + notes).
  - [ ] Any broken journey is fixed or escalated with repro steps.
  - [ ] Smoke-test checklist completed in `docs/dev/audit/smoke-test-checklist.md`.
- **Deliverable Path**: `docs/dev/audit/smoke-test-checklist.md`

---

### TSK-10: Regression & Edge-Case Hardening Pass
- **Epic**: 4 — Smoke & Auto QA | **Est.**: 3.0 hr | **Difficulty**: Hard
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Hunt for bugs the happy path misses — boundary conditions, race conditions, and error paths across the whole app.
- **Scope**: Overlapping reservation attempts on the same slot; booking at slot boundaries (:00/:15/:30/:45); expired/invalid booking tokens; double-submit forms; SQL injection & XSS probes on every input; oversized inputs; missing/invalid CSRF tokens; role-escalation attempts (customer hitting admin URLs); SQLite fallback mid-session; empty states (no restaurants, no menu items, no reservations).
- **Definition of Done**:
  - [ ] Each edge case above is exercised and the result recorded.
  - [ ] Confirmed bugs are fixed with regression coverage or documented as known-limitations.
  - [ ] Findings written to `docs/dev/audit/edge-case-report.md`.
- **Deliverable Path**: `docs/dev/audit/edge-case-report.md`

---

```
================================================================================
EPIC 5: MANUAL QA — CROSS-PLATFORM & DEPLOYMENT (3 BROAD TICKETS)
================================================================================
```

### TSK-11: Manual QA — Desktop Browsers
- **Epic**: 5 — Manual QA | **Est.**: 3.0 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Verify the app behaves correctly across the major desktop browsers evaluators will realistically use.
- **Scope**: Google Chrome, Microsoft Edge, Mozilla Firefox — login flows, all forms (create/edit/delete), navigation, theme switcher, session persistence, CSRF behavior, print styles if applicable.
- **Definition of Done**:
  - [ ] Each browser completes the core journeys without layout breakage or console errors.
  - [ ] Any browser-specific bug is fixed or documented.
  - [ ] Results matrix written to `docs/dev/audit/browser-matrix.md`.
- **Deliverable Path**: `docs/dev/audit/browser-matrix.md`

---

### TSK-12: Manual QA — Mobile & Tablet Viewports
- **Epic**: 5 — Manual QA | **Est.**: 3.0 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Verify responsive behavior and touch usability on phone and tablet sizes — evaluators WILL check this.
- **Scope**: Mobile Safari (iOS), Chrome Android, tablet viewports (iPad/Galaxy Tab); floor-plan grid usability on small screens; form input UX; nav collapse; booking flow on touch; 15-minute slot picker usability.
- **Definition of Done**:
  - [ ] All key screens are usable at 375px, 768px, and 1024px widths.
  - [ ] No horizontal scroll, clipped buttons, or unreachable forms.
  - [ ] Findings + screenshots written to `docs/dev/audit/viewport-report.md`.
- **Deliverable Path**: `docs/dev/audit/viewport-report.md`

---

### TSK-13: Manual QA — XAMPP/Offline Installation Audit
- **Epic**: 5 — Manual QA | **Est.**: 2.5 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Prove the XAMPP distribution path actually works on a clean machine — this is the evaluator's likely fallback environment.
- **Scope**: Fresh Windows 10/11 XAMPP install; extract `dist/` package; complete setup per docs; run through smoke journeys; document every friction point; verify offline operation (no CDN calls).
- **Definition of Done**:
  - [ ] Clean-install walkthrough completes with zero undocumented steps.
  - [ ] Any setup bug is fixed or documented with workaround.
  - [ ] Audit report written to `docs/dev/audit/xampp-install-report.md`.
- **Deliverable Path**: `docs/dev/audit/xampp-install-report.md`

---

```
================================================================================
EPIC 6: UI/UX POLISH (3 BROAD TICKETS) — NEW FOCUS
================================================================================
Goal: Make the interface look and feel finished — evaluators judge visuals.
Rules: zero inline styles, CSS custom properties only, no external assets/CDN.
```

### TSK-14: UI Polish — Visual Consistency & Theme Refinement
- **Epic**: 6 — UI/UX Polish | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Pass over every screen and make the visual language consistent, polished, and professional.
- **Scope**: Spacing/alignment rhythm; card styling consistency; button hierarchy; table readability; empty-dashboard states; loading indicators; the three tenant themes (lyra/hiraya/katipunan) each feeling intentional; favicon/branding assets.
- **Definition of Done**:
  - [ ] Side-by-side review of all major screens shows consistent spacing, typography, and component styling.
  - [ ] All fixes respect zero-inline-style and CSP rules.
  - [ ] Before/after screenshots captured under `docs/specimens/screenshots/`.
- **Deliverable Path**: Updated `src/public/assets/css/` + `src/app/Views/` + screenshot evidence

---

### TSK-15: UI Polish — Accessibility & Responsiveness
- **Epic**: 6 — UI/UX Polish | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Bring every page up to solid accessibility and responsive standards.
- **Scope**: Semantic HTML audit (headings, landmarks, labels); keyboard navigability (tab order, focus states, skip links); color-contrast check across all three themes; `aria-*` attributes on interactive elements; responsive breakpoints verified; reduced-motion respect.
- **Definition of Done**:
  - [ ] Every page is fully keyboard-navigable with visible focus states.
  - [ ] Contrast ratios meet WCAG AA in all themes.
  - [ ] Accessibility checklist completed in `docs/dev/audit/a11y-audit.md`.
- **Deliverable Path**: `docs/dev/audit/a11y-audit.md` + view/CSS fixes

---

### TSK-16: UI Polish — UX Copy, Empty States & Error Messages
- **Epic**: 6 — UI/UX Polish | **Est.**: 3.0 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Make every word the user sees clear, friendly, and professional — microcopy is part of the grade.
- **Scope**: Button labels & action verbs; form placeholders/help text; empty states ("No reservations yet — book your first table!"); error messages (human-readable, no stack traces/technical jargon); success confirmations; nav labels; login page copy.
- **Definition of Done**:
  - [ ] Every user-facing string is reviewed; inconsistent or robotic copy is rewritten.
  - [ ] No raw PHP errors, SQL messages, or debug output can reach users.
  - [ ] Copy changes documented in `docs/dev/audit/ux-copy-pass.md`.
- **Deliverable Path**: `docs/dev/audit/ux-copy-pass.md` + view text updates

---

```
================================================================================
EPIC 7: DOCUMENTATION DELIVERABLES (3 BROAD TICKETS)
================================================================================
```

### TSK-17: User Documentation — All Persona Guides
- **Epic**: 7 — Docs | **Est.**: 4.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Produce illustrated end-user documentation covering every persona that touches the system.
- **Scope**: Diner portal guide (discover → book → waitlist → reviews → deposits/loyalty); Restaurant Manager guide (floor plan, reservations, menu/86-list, inventory, POs, staff RBAC, analytics, review moderation); SuperAdmin guide (tenant provisioning, feature flags, audit logs); staff-role quick references.
- **Definition of Done**:
  - [ ] One polished guide per persona exists under `docs/user-guides/` with screenshots.
  - [ ] Steps match the actual UI exactly (verified by walking them).
  - [ ] Language is beginner-friendly, consistent in tone.
- **Deliverable Path**: `docs/user-guides/`

---

### TSK-18: Evaluator Aids — Cheat Sheet, Glossary & Quick Reference
- **Epic**: 7 — Docs | **Est.**: 2.5 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Create leave-behind materials that make the evaluators' job effortless.
- **Scope**: 1-page evaluator quickstart/cheat sheet (URLs, demo accounts, key features); glossary of IM & restaurant-ERP terms; architecture one-pager for non-technical readers; printed-handout-ready PDF versions.
- **Definition of Done**:
  - [ ] Cheat sheet fits one page and contains everything an evaluator needs to try the system.
  - [ ] Glossary covers all domain terms used in the monograph.
  - [ ] All files exist under `docs/evaluator/` in print-ready form.
- **Deliverable Path**: `docs/evaluator/`

---

### TSK-19: Monograph Proofread & Print-Ready Deliverable
- **Epic**: 7 — Docs | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Final quality pass on the academic monograph before binding/submission.
- **Scope**: Typographical & spelling proofread of `paper/`; citation cross-check against `references.bib`; figure/table numbering; print preparation & bookbinding checklist; final `main.pdf` rebuild verification.
- **Definition of Done**:
  - [ ] Zero known typos/formatting defects remain (or are logged).
  - [ ] All citations resolve; no broken references.
  - [ ] Print checklist completed and final PDF confirmed building cleanly.
- **Deliverable Path**: `paper/main.pdf` + `docs/evaluator/print-checklist.md`

---

```
================================================================================
EPIC 8: DEFENSE PREPARATION (3 BROAD TICKETS)
================================================================================
```

### TSK-20: Defense Preparation — Q&A Bank & Demo Script
- **Epic**: 8 — Defense | **Est.**: 3.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Prepare the team intellectually for the oral defense and live demo.
- **Scope**: Top ~25 tough evaluator questions with formulated answers; member-by-member answer assignments; live demo operator script (5-min timeboxed); sabotage drill demonstration plan; contingency plans for tech failures.
- **Definition of Done**:
  - [ ] Q&A bank exists covering architecture, security, DB design, testing, and "why vanilla PHP" questions.
  - [ ] Every member knows their assigned topics and has rehearsed answers.
  - [ ] Demo script aligns exactly with `docs/DEMO-RUNBOOK.md`.
- **Deliverable Path**: `docs/defense/qa-bank.md` + `docs/defense/demo-script.md`

---

### TSK-21: Rehearsal, Logistics & Hardware Readiness
- **Epic**: 8 — Defense | **Est.**: 2.5 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Run full-dress rehearsals and eliminate all presentation-day risk.
- **Scope**: Full group rehearsal with timing; HDMI/audio/clicker checks; offline backup USB with complete runnable package; presentation-day logistics plan; printed materials inventory.
- **Definition of Done**:
  - [ ] At least one full timed rehearsal completed by the whole group.
  - [ ] Backup USB boots/runs the app offline (verified).
  - [ ] Logistics checklist completed in `docs/defense/logistics.md`.
- **Deliverable Path**: `docs/defense/logistics.md` + backup USB

---

### TSK-22: Peer Evaluation & Contribution Documentation
- **Epic**: 8 — Defense | **Est.**: 1.5 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Satisfy the course's individual-accountability requirements.
- **Scope**: Peer evaluation forms completed honestly per member; individual contribution log verified against git history; each member's specific deliverables documented.
- **Definition of Done**:
  - [ ] Peer evaluation forms are filled out for every member.
  - [ ] Contribution log matches `git log` reality.
  - [ ] Files stored under `docs/defense/`.
- **Deliverable Path**: `docs/defense/peer-evaluations/`

---

```
================================================================================
EPIC 9: FINAL INTEGRATION & SUBMISSION (2 BROAD TICKETS)
================================================================================
```

### TSK-23: Final Integration Check — Everything Works Together
- **Epic**: 9 — Integration | **Est.**: 2.0 hr | **Difficulty**: Medium
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: One last end-to-end validation that all deliverables, features, and polish work together on a fresh environment.
- **Scope**: Fresh clone → `just doctor` → `just setup` → `just up` → full smoke journeys → demo runbook phases → verify all themes, all roles, all seeded content; confirm docs links all resolve (`just check-links`).
- **Definition of Done**:
  - [ ] Fresh-environment walkthrough completes with zero errors.
  - [ ] Every demo runbook phase works on the final build.
  - [ ] Sign-off recorded in `docs/dev/audit/final-integration.md`.
- **Deliverable Path**: `docs/dev/audit/final-integration.md`

---

### TSK-24: Submission Packaging — Final Deliverables Assembly
- **Epic**: 9 — Integration | **Est.**: 2.0 hr | **Difficulty**: Easy
- **Target Assignee**: `[ ] Unassigned (Volunteer)`
- **Goal**: Assemble, verify, and submit every required course deliverable.
- **Scope**: Final video link; slide deck files; monograph PDF; user guides; source repository access; XAMPP package; any physical print requirements; submission checklist per course rubric.
- **Definition of Done**:
  - [ ] Every rubric deliverable exists, is accessible, and is verified working.
  - [ ] Submission checklist completed with links/locations recorded.
  - [ ] Team lead gives final sign-off.
- **Deliverable Path**: `docs/evaluator/submission-checklist.md`

---

## 4. Quick Reference: Which Ticket Needs What

| If you want to work on… | Pick from… |
|---|---|
| Video & media | TSK-01 → TSK-03 (sequential) |
| Slides | TSK-04 |
| Menu/data/seeds | TSK-05 → TSK-07 |
| Testing & QA (auto + manual + smoke) | TSK-08 → TSK-13 |
| Making the UI look/feel great | TSK-14 → TSK-16 |
| User docs & evaluator aids | TSK-17 → TSK-19 |
| Oral defense prep | TSK-20 → TSK-22 |
| Final integration & submission | TSK-23 → TSK-24 |

> **Reminder**: Claim tickets in the team chat first (see TEAM-ONBOARDING-GUIDE.md Chapter 5), then mark them here. One ticket per person at a time.
