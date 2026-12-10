---
name: Task Ticket
about: Propose or track a bounded bug fix, feature, or documentation task
title: "[TASK]: <imperative summary>"
labels: ["task"]
assignees: ""
---

## 1. Task Overview

- **Area**: `[e.g., Client ERP, Customer Portal, SuperAdmin, Docs, Paper]`
- **Priority**: `[Low / Medium / High]`

---

## 2. Problem Statement & Objective

<!-- Describe what needs to be created, tested, written, or fixed, and why it is important for the project or academic rubric. Include reproduction steps for bugs. -->

---

## 3. Target Deliverables & Affected Files

<!-- List the exact paths of the files to be created or modified. -->
- `docs/...` or `src/app/...` or `paper/sections/...`

---

## 4. Definition of Done (DoD)

Before marking this task as complete, verify that every item below is fulfilled:

- [ ] Deliverable exists at the specified target path.
- [ ] Content adheres to project guidelines (no inline styles, `declare(strict_types=1);`, academic paper standards where applicable).
- [ ] If code or views were modified: `just test` passes with exit code 0.
- [ ] Changes arrive via a Pull Request targeting `main`.

---

## 5. References

- **Engineering invariants**: [AGENTS.md](../../AGENTS.md)
- **Modification guides**: [docs/MODIFICATION-GUIDES.md](../../docs/MODIFICATION-GUIDES.md)
- **Known findings**: [docs/ADVERSARIAL-TESTING.md](../../docs/ADVERSARIAL-TESTING.md)
