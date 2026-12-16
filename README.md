# Agent team template

A GitHub template for building a product with an automated team of AI agents. You write the spec and make a few owner decisions; the agents do the analysis, requirements, UX, architecture, stories, code, tests, reviews and docs, and Zamolxe (Orchestrator) runs them, checks every gate and merges through pull requests.

It is built on [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) (v6.12.4, installed in `_bmad/` and `.claude/skills/`) and Claude Code. It was extracted from a project where this team built a web app over 32 stories, so the factory is used in practice. The product code is not included.

## What you get

| Part | Where |
|---|---|
| 6 BMAD agents: Pompiliu (Analyst), Onofrei (PM), Safta (UX Designer), Loredan (Architect), Marghioala (Developer), Eufrosina (QA) | `.claude/skills/`, renamed and tuned by `_bmad/custom/*.toml` |
| 4 custom agents: Veronel (Security & Compliance), Pacala (DevOps), Filofteia (Code Reviewer), Aglaia (Knowledge Keeper) | `.claude/agents/` |
| Zamolxe (Orchestrator): a Python CLI that runs the 9 stages with headless `claude -p` | `orchestrator/`, stage table `sdlc/pipeline.yaml`, prompts `sdlc/prompts/` |
| Guardrails: no `terraform apply`, no push or merge to `main`, no SSH, no unapproved external system | `.claude/settings.json`, `.claude/hooks/guard.py` |
| Standards with rule IDs, followed by one agent and verified by another | `docs/standards/` (seeds to adapt) |
| CI: orchestrator tests, secret scan, vulnerability scan, one required `ci` check | `.github/workflows/ci.yml` |
| How it all fits together | `docs/automation-plan.md` |

## Start a new project

You need these on the machine that runs the orchestrator, because the gates run their commands there, not in CI:

| Tool | Needed for |
|---|---|
| Git and `gh` (signed in) | Branches, worktrees, PRs, issues |
| Python 3.12+ and [uv](https://docs.astral.sh/uv/) | The orchestrator and its tests |
| Node.js 20+ | Installing and updating BMAD (`npx bmad-method install`) |
| Claude Code, signed in with a Claude subscription | Every agent step |
| [Terraform](https://developer.hashicorp.com/terraform/install) 1.x | Stage 6: the `terraform_plan` gate runs `fmt`, `init -backend=false`, `validate` and `test` offline, so no cloud account is needed. Without `terraform` on `PATH` the gate fails and the stage escalates. If your product has no infrastructure, remove the `infra` stage from `sdlc/pipeline.yaml` and the `terraform_plan` list from `AGENTS.md` instead |
| Your product's toolchain (for example a JDK, Node, Go, Playwright browsers, Docker) | The `tests` gate, once you add the product's commands to the `sdlc-commands` block in `AGENTS.md`. Install each tool before adding its command |

Use macOS or Linux (WSL on Windows). **For the whole way to a deployed app** (GitHub Actions policy, a protected `production` environment, the cloud account, Terraform state, OIDC identities, DNS, deploy access, external-system credentials), go through [`docs/end-to-end-checklist.md`](docs/end-to-end-checklist.md).

1. **Create your repo** from this template ("Use this template" on GitHub, or `gh repo create my-app --template <this repo> --public --clone`). Use a public repo or a paid plan: auto-merge and rulesets need one.
2. **Fill in the placeholders:** `python3 scripts/init_project.py --name my-app --owner <your-github-login>`. It sets the project name and makes you the only login allowed to start issue runs. `--check` lists what is left.
3. **Write the spec:** `docs/initial-spec.md`, constraints first. This is the main input of the whole run.
4. **Adapt the rest:**
   - `AGENTS.md`: the "Product" section (every agent reads this file on every step; keep it short).
   - `docs/standards/`: keep the generic rules, adapt the ones about external systems, and leave the TBD parts for Loredan (Architect).
   - `docs/source-register.md`: one row per external system the product will call, Status `Proposed`. You approve each one later, by hand.
   - `sdlc/pipeline.yaml`: `run_budget_usd` (estimated usage that stops a run), `max_parallel`, and optionally `default_model` and `default_effort`.
5. **Check the factory:**
   - `python3 .claude/hooks/test_guard.py`
   - `cd orchestrator && uv run pytest -q && uv run ruff check`
   - `uv run sdlc run --dry-run` (exit 0; fake agents, nothing billed)
6. **Push the first commit yourself.** The guard stops agents, including Claude in your terminal, from pushing to `main`.
7. **Set up GitHub:**
   - Settings → General → turn on **Allow auto-merge**.
   - Settings → Rules → new branch ruleset on the default branch: restrict deletions, block force pushes, require a pull request (0 approvals), require the `ci` status check, and leave "require branches to be up to date" off.
   - Create the labels: `gh label create escalation`, `gh label create factory`, `gh label create owner-review`.
   - In an organisation, check that its Actions policy allows the new repo (Organisation settings → Actions → General). Otherwise no workflow runs and no PR can pass `ci`.
8. **Check the Claude sign-in:** keep "extra usage" credits off, so a plan limit pauses the run instead of buying credits. Unset `ANTHROPIC_API_KEY`; the preflight refuses to run with one unless `allow_api_key: true`.
9. **Run:** in a separate terminal, `cd orchestrator && uv run sdlc run`. Watch with `uv run sdlc status`.

**Before stories start (important).** The tests gate runs only the commands in the `sdlc-commands` block of `AGENTS.md`, and only you can change that block. Your product's build and test commands don't exist until stage 4 picks the stack. So pause after the planning PR (stage 5) with `uv run sdlc pause`, add the commands in your own PR once their code is on `main`, and `uv run sdlc resume <run-id>`. Otherwise early stories merge with only the orchestrator's tests as a gate.

## Day to day

| You want to | Command (from `orchestrator/`, with `uv run`) |
|---|---|
| See what is running, the budget, and what waits for you | `sdlc status [<run-id>]` |
| Pause gracefully / stop now / continue | `sdlc pause`, `sdlc stop`, `sdlc resume <run-id>` |
| Add one story or fix later | Write a GitHub issue with a fenced `yaml` block (`depends_on`, `touches`, `sources`, optional `acceptance`), then `sdlc story <issue>` or `sdlc fix <issue>` |
| Change the factory itself | Label the issue `factory`; its PR comes labelled `owner-review` for you to merge |
| See estimated cost per agent, stage or model | `sdlc usage --all --by agent` |

Only one run holds the lock; other commands are queued and start when it ends. Exit codes: 0 passed, paused or queued; 1 error or refused; 2 escalated, blocked or awaiting you.

**Your decisions** (everything else is automatic):

| When | What you do |
|---|---|
| An issue labelled `escalation` opens | Read the verdicts and logs it lists, fix the input (spec, story, config), then `sdlc resume <run-id>` |
| A PR labelled `owner-review` opens | Review and merge or close it. Agents cannot change the factory, the gate commands or the guardrails without you |
| A story needs an external system | Set its row in `docs/source-register.md` to `Approved YYYY-MM-DD`, in your own PR |
| Infrastructure is ready | Run `terraform apply` yourself; agents only run offline checks |
| The run stops on budget | Raise `run_budget_usd` in your own PR |

## Things that bit us

- `sdlc resume` refuses a run whose `sdlc/pipeline.yaml` steps changed since it started. Merge pipeline changes between runs.
- Parallel stories can take the same next ADR number; the second PR conflicts and escalates. Renumber by hand and resume.
- Never run `gradlew --stop`, a broad `pkill` or similar while a run is live: it kills the gate processes in the story worktrees.
- Each story gets a worktree in `../<repo>-worktrees/` (a few hundred MB with dependencies). Remove finished ones with `git worktree remove <path>`, then `git worktree prune`.
- The guard reads Bash commands as text: a command that merely mentions a blocked domain or `terraform apply` is denied. Write content with a file tool or a script file.
- On a subscription, the dollar figures are estimates; the real limits are the plan's 5-hour and weekly windows. In the original project, the first 27 stories of a web app used about $390 of estimated usage.

## Where the knowledge lives

| Layer | Where |
|---|---|
| Rules | `AGENTS.md` (`CLAUDE.md` imports it), `docs/standards/`, and a `CLAUDE.md` per folder as the code grows |
| Decisions | `docs/adr/` (the factory's own decisions are 0001–0005, 0019, 0021–0025; number yours from 0026) and the architecture spines in `_bmad-output/planning-artifacts/architecture/` |
| Plans and run state | `_bmad-output/` (brief, PRD, UX, epics, sprint status, and `sdlc/runs/`) |

The orchestrator's design is its spine, `_bmad-output/planning-artifacts/architecture/architecture-orchestrator-2026-11-16/`. That spine, its reviews and the factory ADRs are kept as they were written, so some of them mention the original project's retailers.

## Updating BMAD

Run `npx bmad-method install` again, then `python3 scripts/apply-persona-names.py` to restore the agent names (`--check` reports only).
