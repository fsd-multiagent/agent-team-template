# Security and compliance standard

- **Followed by:** Marghioala (Developer), Pacala (DevOps), Loredan (Architect)
- **Verified by:** Veronel (Security & Compliance)
- **Sources:** the constraints in `docs/initial-spec.md`, and `docs/source-register.md`. This file turns those sources into controls that can be checked.
- **Status:** seed. Adapt S-2 to S-8 to the external systems your product uses; delete the ones that do not apply and say so here.

## Access to external systems

An external system is any service, API or site the product contacts that the team does not own.

- **S-1** Code may contact an external system only if it is marked **Approved** in `docs/source-register.md`. Only a human changes that status. Agents may draft a register row with Status `Proposed`, but never approve one.
- **S-2** Use each external system only as its terms allow: its public API or public pages, with the credentials it issued for this purpose. Never create accounts or accept terms on the owner's behalf.
- **S-3** Make only the calls a user action needs. Never crawl, bulk-download or prefetch.
- **S-4** Respect the system's published limits: robots.txt, API quotas, documented rate limits.
- **S-5** Each external system has a rate limit and a concurrency limit in configuration. Honor `Retry-After`, back off on errors, and set timeouts.
- **S-6** Identify the product honestly (user agent or API client name with a contact URL). Never use proxies, CAPTCHA solving, fingerprint spoofing or header impersonation. If a system blocks the product, stop and flag it; never work around the block.
- **S-7** Store only the facts the product needs from an external system, with the time they were fetched. Never store copied content beyond that.
- **S-8** Each external system has a kill switch that works without a deploy, through configuration the app reloads.

## Application

- **S-9** Store no personal data unless the spec requires it, and then only what it requires. Never log IP addresses (see `coding.md` C-9).
- **S-10** Never put secrets in the repo, images, logs or committed infrastructure state. CI reaches the cloud through OIDC and uses repository secrets for everything else.
- **S-11** Validate every input on the server. No input is placed into a URL, query or command without being encoded.
- **S-12** Pin dependency versions. CI runs a dependency vulnerability scan, and a known critical vulnerability is a blocker.
- **S-13** Serve over TLS only. Expose only the ports the product needs. Administrative access (for example SSH) is restricted to the deploy path.

## Review duties of Veronel (Security & Compliance)

- **Stage 3 (PRD):** check that every security, privacy and compliance constraint in the spec is a requirement with acceptance criteria.
- **Stage 4 (architecture):** check that S-1 to S-8 are enforced in code through the shared client (`coding.md` C-12), and are not left to convention.
- **Stage 7 (diff):** check every change against S-1 to S-13. Draft rows for `docs/compliance-register.md` linking requirement, control and evidence.
