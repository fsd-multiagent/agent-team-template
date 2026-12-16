# Coding standard

- **Followed by:** Marghioala (Developer)
- **Verified by:** Filofteia (Code Reviewer)
- **Status:** seed. Loredan (Architect) completes the parts marked TBD at stage 4, once the stack is chosen.

## General

- **C-1** Implement only what the story's acceptance criteria ask for. Leave out extra features and unrelated refactoring.
- **C-2** Write tests first. Every acceptance criterion has at least one test that fails before the change and passes after it (see `testing.md`).
- **C-3** Public APIs are designed contract-first. Change the contract file first (for example an OpenAPI document), then regenerate servers and clients. Never edit generated code by hand. TBD at stage 4: the contract file's path.
- **C-4** Never put secrets, keys or tokens in code, tests, fixtures or logs. Configuration comes from environment variables.
- **C-5** Code specific to one external system lives only in that system's integration module. Other code never hard-codes an external system's name, URL or format. The list of external systems comes from configuration and `docs/source-register.md`.
- **C-6** TBD at stage 4: the product's main domain rule (for example how data from external systems is parsed, or how a core calculation is done), written so it can be tested.
- **C-7** Missing or invalid data is reported as missing. It is never replaced by a default that looks like a real value (`0`, an empty string, a guess).
- **C-8** Each call to an external system has its own timeout and error handling. When one fails, the response marks that part as failed and still returns the rest.
- **C-9** Logs record what happened, with identifiers and timings. They never contain an IP address, a client user agent, or other personal data.
- **C-10** Keep diffs small and focused. Don't leave dead code, commented-out code or TODOs without a story reference.
- **C-11** Before editing a folder, read its `CLAUDE.md` if it has one.
- **C-12** Every outbound call to an external system goes through one shared client, which enforces the rules in `security-compliance.md`. Integration modules never open their own connections.

## Stack rules (TBD at stage 4)

Loredan (Architect) adds the stack's conventions here with their own IDs, for example `C-B1`… for the backend and `C-W1`… for the web app: module layout and allowed dependencies, dependency injection, formatter and linter, how tests are run. Each rule names the command or test that enforces it.
