# How the factory works

This file describes the automated SDLC: the stages, the agents, the orchestrator, the guardrails and the few points where the owner acts. Agents cite its sections (§3 for the roster, §5 for guardrails), so keep the section numbers.

## 1. Decisions

| # | Decision |
|---|---|
| O1 | **A custom orchestrator**, Zamolxe (Orchestrator), drives the stages. BMAD skills are the agents' workflows. |
| O2 | **No human approval gates between stages.** The orchestrator checks every gate. A human acts only at the points in §6. |
| D1… | TEMPLATE: the product decisions that frame the work (scope, target platform, what is out of scope). |

## 2. The stages

| Stage | Agents | Runs | Gate before the next stage (checked by the orchestrator) |
|---|---|---|---|
| 1. Analysis | Analyst | Alone | The product brief exists and covers the spec |
| 2. Requirements | PM | Alone | The PRD exists, and every requirement has acceptance criteria |
| 3. Design | UX Designer, and Security & Compliance (reviews the PRD) | **In parallel** | Both documents exist and have no blocker findings |
| 4. Architecture | Architect, then Security reviews it | In sequence | No blockers. Otherwise back to the Architect |
| 5. Breakdown | PM (epics and stories), then Architect (readiness check) | In sequence | Readiness passes. Otherwise back to the PM |
| 6. Infrastructure | DevOps (Terraform, CI/CD) | Alone, or alongside the first stories | The `terraform_plan` gate passes |
| 7. Build, per story | Developer → QA tests → Code Reviewer and Security (in parallel) → fixes | Independent stories **in parallel**, each in its own git worktree | Tests pass and there are no blocker findings, within `max_rounds` fix rounds. Otherwise escalate |
| 8. Integrate | Rebase, tests again, PR, CI, merge | Per story | CI is green |
| 9. Learn | Knowledge Keeper after each story; retrospective after each epic | Alone | Docs and registers are updated |

**What sends work back.** A failed gate sends the work back to the stage named in the table. After `max_rounds` attempts (3 by default), the orchestrator escalates. Each loop is bounded, so the pipeline never retries forever. The table itself is data: `sdlc/pipeline.yaml`.

## 3. The agents

| # | Name | Position | Implemented by | Source | Stages |
|---|---|---|---|---|---|
| 1 | 📊 **Pompiliu** | Analyst | `bmad-product-brief -H` | BMAD | 1 |
| 2 | 📋 **Onofrei** | PM | `bmad-prd -H` (validate mode at the gate); epics and stories via `bmad-create-epics-and-stories` | BMAD | 2, 5 |
| 3 | 🎨 **Safta** | UX Designer | `bmad-ux` → `DESIGN.md`, `EXPERIENCE.md` | BMAD | 3 |
| 4 | 🛡️ **Veronel** | Security & Compliance | `security-compliance-reviewer`. Read-only: checks access to external systems, the source register and privacy. Drafts register rows but never approves them | **Custom** | 3, 4, 7 |
| 5 | 🏗️ **Loredan** | Architect | `bmad-architecture` → architecture and ADRs; readiness check via `bmad-sprint-planning` | BMAD | 4, 5 |
| 6 | ⚙️ **Pacala** | DevOps | `devops-release`. Terraform, deployment files, GitHub Actions. Runs offline checks only, never `apply` | **Custom** | 6 |
| 7 | 💻 **Marghioala** | Developer | `bmad-build-auto`, one story per worktree | BMAD | 7 |
| 8 | 🧪 **Eufrosina** | QA | `bmad-testarch-atdd` / `bmad-testarch-automate`: tests from the acceptance criteria | BMAD TEA | 7 |
| 9 | 🔍 **Filofteia** | Code Reviewer | `bmad-code-review`, plus the custom `code-reviewer` lens for project conventions | BMAD + **custom** | 7 |
| 10 | 📚 **Aglaia** | Knowledge Keeper | `knowledge-keeper`. Keeps docs, the ADR index and the registers in step with the code. Runs `bmad-retrospective -H` for each epic | **Custom** + BMAD | 9 |
| — | 🎼 **Zamolxe** | Orchestrator (not an LLM agent) | `orchestrator/`. Runs the stages, checks gates, opens PRs, escalates | **Custom** code | all |

BMAD personas are renamed through `_bmad/custom/<skill>.toml` (`agent.name`) and `scripts/apply-persona-names.py`. To rename an agent, change it there, in `sdlc/pipeline.yaml` (`agents`) and in `AGENTS.md`.

## 4. The orchestrator

- A Python CLI in `orchestrator/`: `sdlc run | story | fix | status | resume | pause | stop | usage`. Commands and settings are in `AGENTS.md`; the design is the orchestrator spine and ADRs 0001–0005, 0019, 0021–0025.
- Each agent step is a **fresh, headless `claude -p` process** with the role's skill or agent, a scoped tool allowlist, and a prompt (`sdlc/prompts/`) that names its input and output files.
- **Gates** are checked by code wherever possible (files exist, test commands exit 0, CI green). Otherwise a separate judge call returns a JSON verdict. The agent that produced the work never judges it.
- **State on disk:** `_bmad-output/sdlc/runs/<run-id>/` holds `state.json`, one log per step, verdicts and escalations. A run resumes after a crash, a pause or an escalation.
- **Git is the record.** Planning stages commit to `sdlc/<run-id>` and merge through one PR. Each story has its own worktree, branch and PR, which auto-merges when CI is green.
- **Parallel stories:** each story lists `depends_on`; up to `max_parallel` independent stories run at once. Stories touching a file in `serial_paths` run one at a time.
- **Escalation:** after `max_rounds`, only that scope stops; the rest continues. The orchestrator opens a GitHub issue labelled `escalation` with verdicts and log paths.
- **Factory changes:** agents may not change the factory directly. Edits to protected paths become `owner-review` PRs that only the owner merges (path tiers in `sdlc/pipeline.yaml`, ADR 0022).

## 5. Guardrails

- **Per-role tool allowlists** in the agent definitions and `.claude/settings.json`. Reviewers and judges are read-only (Read, Grep, Glob) and return their verdict as JSON (`docs/standards/review-findings.md`). Writing roles get plain `Bash`; the deny rules and the guard hook are its boundary.
- **`.claude/settings.json`** turns off bypass mode and denies `terraform apply`/`destroy`, pushes to `main`, `ssh`/`scp`/`sftp`, and reading `.env`, Terraform state and variables, `~/.ssh` and cloud credentials.
- **`.claude/hooks/guard.py`** runs before every Bash, WebFetch, Edit/Write and MCP call, and blocks the call if it fails itself:
  - **G1** terraform apply, destroy, import and state changes
  - **G2** pushes to `main`, `gh pr merge`, and API calls that change `main` or its protection
  - **G3** SSH and remote-command tools
  - **G4** network access to a domain listed in `docs/source-register.md` (or in the guard's `ALWAYS_BLOCKED`) that is not `Approved`
  - **G5** setting a register row to `Approved`, and Bash writes to the register or the guardrail files
  - Tests: `python3 .claude/hooks/test_guard.py`.
- **Limits:** the guard parses commands; it does not sandbox them. In the product, the shared client for external systems (C-12, S-1) is the control.
- **Budgets and bounds:** `run_budget_usd`, `max_rounds`, `max_parallel`, per-step timeouts and model, effort and turn caps.
- **Audit:** every agent action ends in a commit, a PR, a verdict file or an issue.

## 6. Your human input

| Point | Why it stays with you | How the run waits |
|---|---|---|
| Approving an external system in `docs/source-register.md` | It is a legal or commercial judgement | Stories whose `sources` are not Approved stay blocked; other stories continue |
| Merging `owner-review` PRs | They change the factory or the gate commands | The run ends `awaiting_owner`; the next command resumes it once you merge |
| `terraform apply` | It changes real cloud resources and costs money | Stage 6 ends at the offline checks. Deploying waits until you apply |
| Escalations | A gate failed `max_rounds` times, or an agent hit a genuine ambiguity | That scope pauses until you fix the input and run `sdlc resume` |

**Tools, accounts and credentials** for the whole way from spec to a deployed app: `docs/end-to-end-checklist.md`.

**Once, during setup** (see `README.md`): set `owners`, `run_budget_usd`, `max_rounds` and `max_parallel`; prepare the GitHub repo (auto-merge, a ruleset requiring `ci`); sign in to Claude Code with a subscription and keep extra-usage credits off.
