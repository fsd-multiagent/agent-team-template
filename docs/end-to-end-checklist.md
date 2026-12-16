# End-to-end checklist: from spec to a running app

Everything a project needs, in the order the run needs it. The README covers the first run; this list covers the whole way to a deployed app. "Who" says whether you do it or an agent does it.

## 1. The machine that runs the orchestrator

The gates run their commands on this machine, in the story worktrees, not in CI. A missing tool fails its gate, and after `max_rounds` the stage escalates.

| # | What | Why | Check |
|---|---|---|---|
| 1.1 | macOS or Linux | The run lock uses `fcntl`; escalation notifications use `osascript` (macOS only; elsewhere they are skipped, so watch the GitHub issues). On Windows use WSL | — |
| 1.2 | Git | Branches and worktrees | `git --version` |
| 1.3 | GitHub CLI `gh` 2.40 or later, signed in | PRs, issues, labels, CI status. The preflight refuses older versions | `gh auth status` |
| 1.4 | Python 3.12+ and [uv](https://docs.astral.sh/uv/) | The orchestrator, its tests, and the BMAD skills' helper scripts (`uv run _bmad/scripts/…`) | `uv --version` |
| 1.5 | Node.js 20+ | Installing and updating BMAD (`npx bmad-method install`), and most web stacks | `node --version` |
| 1.6 | Claude Code (`claude`) signed in with a Claude subscription | Every agent step. For runs longer than a sign-in lasts, create a long-lived token with `claude setup-token` and export it as `CLAUDE_CODE_OAUTH_TOKEN`. Never set `ANTHROPIC_API_KEY` or another provider credential: the preflight refuses them (AD-23) | `claude --version` |
| 1.7 | [Terraform](https://developer.hashicorp.com/terraform/install) 1.x | Stage 6: the `terraform_plan` gate runs `fmt`, `init -backend=false`, `validate` and `test` offline (no cloud account needed). A product without infrastructure removes the `infra` stage from `sdlc/pipeline.yaml` and the `terraform_plan` list from `AGENTS.md` | `terraform version` |
| 1.8 | The product's toolchain, chosen at stage 4 (for example a JDK, Go, a Node version pinned in the project) | The `tests` gate runs the product's commands once you add them to the `sdlc-commands` block | Each command in the block runs by hand |
| 1.9 | Playwright browsers, if end-to-end tests use Playwright (T-4; the QA skills default to it) | E2E tests in the `tests` gate | `npx playwright install` in the project that declares it |
| 1.10 | Docker, if the architecture builds containers and a gate command or test needs it | Image builds or container tests in the gates | `docker info` |
| 1.11 | Disk space: about 0.5 GB per story worktree, plus dependencies | Each story gets a worktree in `../<repo>-worktrees/` | Remove finished ones with `git worktree remove` |
| 1.12 | A machine that stays awake | A full run takes many hours (the original project's took about a day of wall-clock time) and pauses at plan limits | Power settings, or `caffeinate -i` on macOS |

## 2. GitHub

| # | What | Who | Why |
|---|---|---|---|
| 2.1 | A public repo, or a paid plan | You | Auto-merge and rulesets |
| 2.2 | **Actions allowed for the new repo** | You (org admin) | An organisation can allow Actions only for selected repositories; then no workflow runs and no PR can pass `ci`. Check Organisation settings → Actions → General |
| 2.3 | Allow auto-merge; a ruleset requiring a PR and the `ci` check on `main` | You | Story PRs merge themselves when CI is green |
| 2.4 | Labels `escalation`, `factory`, `owner-review` | You | The orchestrator uses them |
| 2.5 | Optional: CODEOWNERS review on factory paths | You | Turn on "Require review from Code Owners" only if you want every agent PR touching those paths to wait for you |
| 2.6 | A protected `production` environment with you as required reviewer | You | Holds the write credentials for deploys and `terraform apply` from CI, so a PR workflow can never use them (I-5) |
| 2.7 | Workflow permissions for images, if the architecture uses GitHub Container Registry | Pacala (DevOps) writes `permissions: packages: write` in the deploy workflow; you set the package's visibility | Image push and pull |

## 3. Cloud (before the first deploy)

The template assumes Terraform; the cloud is chosen at stage 4. Stage 6 needs none of this, because its gate is offline. The first `terraform plan` in CI and the first deploy need all of it.

| # | What | Who | Why |
|---|---|---|---|
| 3.1 | A cloud account and subscription, with a budget alert | You | I-8 |
| 3.2 | The remote state backend (for example a storage bucket and container), created by hand once | You | Terraform cannot create its own backend (I-4). Name it in repository variables |
| 3.3 | Two CI identities through OIDC: a **read-only** one for `terraform plan` on PRs, and a **write** one available only in the `production` environment | You | No long-lived keys (I-5, S-10); a PR can never change real resources |
| 3.4 | Repository variables for the identities, the subscription and the state backend | You | Pacala (DevOps) writes the workflows to read them; the exact names are in `infra/README.md` once stage 6 writes it |
| 3.5 | A `terraform plan` workflow on PRs | Pacala (DevOps) at stage 6 | Not in the template. It arrives as an `owner-review` PR because it is under `.github/workflows/` |
| 3.6 | `terraform apply` | You, by hand or through the `production` environment | Agents never apply (I-2) |
| 3.7 | A DNS name and TLS | Chosen at stage 4; you create the record if it is not automatic | HTTPS (S-13) |
| 3.8 | Deploy access (for example an SSH deploy key as a repository secret, or a platform token) | You | CI deploys after merge (I-7) |
| 3.9 | A contact address for budget alerts | You | I-8 |

## 4. External systems the product calls

| # | What | Who | Why |
|---|---|---|---|
| 4.1 | A row in `docs/source-register.md` for each one, set to `Approved YYYY-MM-DD` | You, in your own PR | Until then the guard blocks agents from reaching it and its stories stay blocked (S-1) |
| 4.2 | Credentials the system issues (API keys), stored as repository or environment secrets | You | Never in the repo (S-10) |
| 4.3 | A contact URL for the product's user agent, if it calls public sites | You | S-6 |
| 4.4 | A scheduled health check workflow | Pacala (DevOps), if the architecture has one (I-10) | Opens an issue when an external system changes |

## 5. During the run

| When | What you do |
|---|---|
| After the planning PR (stage 5) | `sdlc pause`, add the product's build and test commands to the `sdlc-commands` block in your own PR, install their toolchain (1.8–1.10), `sdlc resume` |
| An `owner-review` PR opens | Review and merge or close it |
| An `escalation` issue opens | Fix the input, then `sdlc resume <run-id>` |
| Stage 6 is merged | Do section 3, then apply |
| The budget runs out | Raise `run_budget_usd` in your own PR |
