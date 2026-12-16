# Initial spec: TEMPLATE product name

<!-- TEMPLATE: this is the main input of the whole run. Stage 1 (Pompiliu (Analyst)) starts from it.
Write constraints first: what must never happen matters more to the agents than nice-to-haves.
Keep it short (2–5 pages). Delete these comments when done. -->

- **Owner:** your name
- **Version:** v1, YYYY-MM-DD

## 1. Context

Why this product exists, and what it is for (a real product, a demo, a learning project). If it is a demo, say so: agents then choose the simplest option that keeps the demo working.

## 2. Problem and value

The problem, for whom, and what changes when it is solved.

## 3. Users

Who uses it, and how many. Say whether there are accounts.

## 4. External systems

Every service, API or site the product will contact, with what it is used for. Each one also needs a row in `docs/source-register.md`, which only you approve. Write "none" if there are none.

## 5. User journeys

The main journeys, step by step. Number them (UJ-1, UJ-2, …): the PRD and the end-to-end tests refer to them.

## 6. Functional requirements

What the product must do. Number them (F-1, F-2, …).

## 7. Non-functional requirements

Performance, availability, accessibility (for example WCAG 2.2 AA), privacy, browsers and devices.

## 8. Constraints and limits

What must never happen: data the product may not store, limits on calling external systems, legal or licence limits, a budget ceiling.

## 9. Out of scope

What the agents must not build, even if it seems useful.

## 10. Technical decisions already made

Stack, hosting target and tools you have already chosen. Everything not listed here is decided by Loredan (Architect) at stage 4.

## 11. Open questions

Questions you want the PRD and the architecture to answer explicitly.

## 12. Success criteria

How you will know it works: a demo script, measurable targets.

Keep this requirement, so the agents tell you how to see the app:

- **F-RUN:** The README has a "Run it on your computer" section with the exact commands to start the app locally, the URL to open, and example input. It is kept up to date with every change, and a test checks that its commands still work.
