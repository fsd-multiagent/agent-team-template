# Infrastructure standard

- **Followed by:** Pacala (DevOps)
- **Verified by:** Veronel (Security & Compliance), plus the `terraform_plan` gate and CI
- **Status:** seed. It assumes Terraform; Loredan (Architect) confirms or changes the target at stage 4.

- **I-1** Every cloud resource is defined in Terraform under `infra/`. Nothing is created or changed by hand in a cloud console.
- **I-2** Every PR that touches `infra/` passes `terraform fmt -check`, `validate` and the Terraform tests offline; a real `plan` runs in CI once the owner provides credentials. **Only a human runs `terraform apply`.** Agents never do.
- **I-3** The network exposes only what the product needs (for example 443, and 80 to redirect). Administrative access is limited to the deploy source.
- **I-4** Terraform state is kept in a remote backend with locking. State files are never committed.
- **I-5** CI authenticates to the cloud through OIDC. No long-lived cloud credentials are stored anywhere. Plans on PRs use a read-only identity.
- **I-6** Runtime images and base images are pinned to an exact version or digest, never `latest`.
- **I-7** Deployment happens only from CI, after a merge to `main`. Agents never open sessions to servers.
- **I-8** Every resource is tagged `project=<name>` and `env=<env>`. A budget alert is set at the owner's ceiling.
- **I-9** Kill switches and runtime configuration live in configuration the app reloads, so they can change without a deploy (`security-compliance.md` S-8).
- **I-10** If the product depends on external systems, a scheduled health check calls each approved one. When it fails, it opens a GitHub issue for a fix run.
