# Testing standard

- **Followed by:** Eufrosina (QA) and Marghioala (Developer)
- **Verified by:** Filofteia (Code Reviewer) and CI
- **Status:** seed. Eufrosina (QA) refines it when the test framework is set up.

- **T-1** Every acceptance criterion has at least one test. The test's name or tag includes the acceptance criterion's ID, so that the traceability matrix can be generated.
- **T-2** Integrations with external systems are tested against recorded fixtures (responses or pages saved once and committed). A fixture holds only the facts the product needs (`security-compliance.md` S-7).
- **T-3** CI never calls a real external system. Live calls happen only in a scheduled health check, if the product has one.
- **T-4** At least one end-to-end test covers each main user journey from the spec, including one external system failing. It runs against stubs.
- **T-5** Tests are deterministic. They use no `sleep` calls and no reliance on wall-clock time or test order. Time and randomness are injected.
- **T-6** Every bug fix starts with a test that reproduces the bug.
- **T-7** Every input the product accepts is tested on valid values, each kind of invalid value, and the boundaries.
- **T-8** The test commands are listed in the `sdlc-commands` block of the root `AGENTS.md`. Zamolxe (Orchestrator) runs exactly those commands at the "tests pass" gate.
