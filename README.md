# Agent team template

Build an app with a team of AI agents. You write what you want (the spec) and make a few owner decisions. The agents do the rest: analysis, requirements, UX, architecture, stories, code, tests, reviews and documentation. Zamolxe (Orchestrator) runs them, checks their work at every step, and merges it through pull requests on GitHub.

It runs on [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) v6.12.4 (already installed in `_bmad/` and `.claude/skills/`) and Claude Code. It was extracted from a project where this team built a web app over 32 stories. The app itself is not included.

**Who this is for:** you can install tools, use a terminal and GitHub, and set up cloud accounts. You don't need to be a developer: the agents write and review the code. Where a decision needs a developer's judgement, this README says how to get Claude Code to explain it and propose the fix.

## Contents

1. [How it works](#how-it-works)
2. [Set up a new project](#set-up-a-new-project)
3. [Run the SDLC, step by step](#run-the-sdlc-step-by-step)
4. [During a run](#during-a-run)
5. [Your decisions, and how to make them](#your-decisions-and-how-to-make-them)
6. [How automatic can it be?](#how-automatic-can-it-be)
7. [After the first version](#after-the-first-version)
8. [Things that go wrong](#things-that-go-wrong)
9. [Reference](#reference)

## How it works

One command, `sdlc run`, takes your spec through 9 stages:

| Stage | Who | Produces |
|---|---|---|
| 1. Analysis | Pompiliu (Analyst) | Product brief |
| 2. Requirements | Onofrei (PM) | PRD with acceptance criteria |
| 3. Design | Safta (UX Designer); Veronel (Security & Compliance) reviews the PRD | UX design and experience docs |
| 4. Architecture | Loredan (Architect); Veronel reviews it | Architecture and decision records (ADRs) |
| 5. Breakdown | Onofrei (PM), then Loredan checks readiness | Epics and stories. All planning merges as one PR |
| 6. Infrastructure | Pacala (DevOps) | Terraform, deployment files, CI/CD workflows |
| 7. Build, per story | Marghioala (Developer), Eufrosina (QA), then Filofteia (Code Reviewer) and Veronel in parallel | Code and tests, up to 3 fix rounds. Up to 3 stories in parallel |
| 8. Integrate | Zamolxe | Rebase, tests again, PR; merges itself when CI is green |
| 9. Learn | Aglaia (Knowledge Keeper) | Docs kept in step with the code; a retrospective per epic |

Each agent step is a separate Claude Code process. Every result is a commit, a PR, a verdict file or a GitHub issue, so you can follow everything on GitHub. Guardrails stop the agents from pushing to `main`, running `terraform apply`, opening SSH sessions or calling an external system you haven't approved. `docs/automation-plan.md` explains the whole design.

## Set up a new project

### What you need

On the machine that runs the orchestrator (the checks run their commands there, not in CI):

| Tool | Why |
|---|---|
| macOS or Linux (WSL on Windows) | The orchestrator's lock; escalation pop-ups work on macOS only |
| Git and GitHub CLI `gh` 2.40+, signed in (`gh auth login`) | Branches, PRs, issues |
| Python 3.12+ and [uv](https://docs.astral.sh/uv/) | The orchestrator |
| Node.js 20+ | BMAD and most web stacks |
| [Claude Code](https://docs.claude.com/en/docs/claude-code), signed in with a Claude subscription | Every agent step |
| [Terraform](https://developer.hashicorp.com/terraform/install) 1.x | Stage 6 checks. Not needed if you remove the infrastructure stage (see [How automatic can it be?](#how-automatic-can-it-be)) |
| Your app's tools, once stage 4 has chosen the stack (for example a JDK, Go, Docker, Playwright browsers) | The tests the agents run |

You also need a machine that stays on: a full run takes from hours to several days, and pauses when your Claude plan's usage limit is reached. `docs/end-to-end-checklist.md` lists everything needed all the way to a deployed app: GitHub, cloud and external systems.

### Steps

1. **Create your repo** from this template: "Use this template" on GitHub, or `gh repo create my-app --template fsd-multiagent/agent-team-template --public --clone`. Make it public, or use a paid GitHub plan: auto-merge and branch rules need one.
2. **Fill in the placeholders:** `python3 scripts/init_project.py --name my-app --owner <your-github-login>`. Only that login can start runs from GitHub issues. `python3 scripts/init_project.py --check` lists what is still to write.
3. **Write the spec** in `docs/initial-spec.md`. It's the main input of the whole run. Put constraints first: what must never happen matters more to the agents than nice-to-haves. Not sure how to start? Open Claude Code in the repo and run `/bmad-forge-idea` or `/bmad-product-brief`: they work out the idea with you through a conversation.
4. **Describe the product in two places:**
   - the "Product" section at the top of `AGENTS.md`: one paragraph; every agent reads it on every step;
   - `docs/source-register.md`: one row per external service or site the app will call, with Status `Proposed`. Leave the table empty if there are none.

   The standards in `docs/standards/` work as they are; the architect fills in the stack-specific parts.
5. **Choose your settings** in `sdlc/pipeline.yaml`:
   - `run_budget_usd`: the run stops when its estimated usage reaches this. 500 suits a small app.
   - `max_parallel`: `1` is slower but avoids most merge conflicts and escalations. Recommended for a first project.
6. **Check that everything works:**
   - `python3 .claude/hooks/test_guard.py`
   - `cd orchestrator && uv run pytest -q && uv run sdlc run --dry-run` (exit 0; fake agents, nothing billed)
7. **Commit and push your setup to `main` yourself** (`git commit -am "Project setup" && git push`), before step 8. Agents, and Claude Code itself, are blocked from pushing to `main`. Once the branch rules of step 8 are on, you can't push to `main` either: every later change of yours goes through a pull request you merge (see [Your own changes](#your-own-changes-go-through-a-pull-request)).
8. **Set up GitHub** (repo Settings):
   - General → turn on **Allow auto-merge**.
   - Rules → Rulesets → new branch ruleset for the default branch: restrict deletions, block force pushes, require a pull request (0 approvals), require the status check `ci`, and leave "require branches to be up to date" off.
   - Actions → make sure workflows are enabled. Then open a test PR (`git switch -c ci-test && git commit --allow-empty -m test && git push -u origin ci-test && gh pr create --fill`) and confirm the `ci` check runs; close it afterwards. No check at all usually means the repo is in an organisation whose Actions policy allows only selected repositories: an org admin adds the repo under the organisation's Settings → Actions → General. The repo's own Actions page can say "enabled" while this blocks it.
   - Create the label for factory changes: `gh label create factory`. The orchestrator creates its other labels itself.
9. **Check the Claude sign-in:**
   - Turn "extra usage" off in your Claude account, so a usage limit pauses the run instead of buying credits.
   - Make sure `ANTHROPIC_API_KEY` is not set; the orchestrator refuses to start with it.
   - For long runs, `claude setup-token` creates a token that won't expire mid-run; export it as `CLAUDE_CODE_OAUTH_TOKEN`.
10. **Start:** follow the next section.

## Run the SDLC, step by step

Once the spec is written and setup steps 4–9 are done. All commands run from `orchestrator/`.

1. **Check once more that you're ready:**
   - `python3 ../scripts/init_project.py --check` shows no placeholders left (only "to write by hand" lines for files you've decided to leave);
   - `git status` is clean and `main` is pushed: the orchestrator refuses to start otherwise.
2. **Start the run** in a terminal you can leave open (or in `tmux` or `screen`): `uv run sdlc run`. A preflight first checks `claude`, `git`, `gh`, your sign-ins and the clean checkout, and names anything missing.
3. **Planning (stages 1–5) runs without you**: about 20 minutes for a small app, a few hours for a large one. Follow it with `uv run sdlc status` in a second terminal. It ends with one PR holding the brief, PRD, UX, architecture and stories, which merges by itself.
4. **When the planning PR merges, pause:** `uv run sdlc pause`. To avoid watching for it yourself, ask Claude Code in a second terminal: *"Watch this repo's PRs and run `uv run sdlc pause` in `orchestrator/` as soon as the planning PR (branch `sdlc/…`) merges."* The same works for the first story (branch `story/…`) in step 6. Read the PRD and the architecture under `_bmad-output/planning-artifacts/`. If something is wrong, fix the spec and ask Claude Code to run `/bmad-correct-course` before any code is written: that's far cheaper than fixing it later.
5. **Merge the standards PR.** During architecture, Loredan (Architect) fills in the stack-specific rules of `docs/standards/`. Agents can't change the standards directly, so this always arrives as a PR labelled `owner-review` while planning goes on. Read it (or ask Claude Code to explain it) and merge it before the stories start: the reviewers check the code against those rules.
6. **Resume until the first scaffold story merges** (`uv run sdlc resume <run-id>`; the run id is in `sdlc status`; about half an hour for a small app), then **pause again** and set up the test commands ([how](#setting-up-the-test-commands-after-the-first-story)). Resume. Stories that started before your commands merged keep the old checks; with `max_parallel: 1` that's only the scaffold story itself.
7. **Infrastructure (stage 6)**, if you kept it: when its PR merges, do the cloud setup and `terraform apply` whenever you're ready. Only deploying waits for it: the agents' own checks need no live cloud.
8. **Stories run by themselves:** code, tests, reviews, merge, docs. Answer any `escalation` issue or `owner-review` PR as described in [Your decisions](#your-decisions-and-how-to-make-them). Each escalation stops only its own story; the others continue.
9. **It's finished** when `uv run sdlc status` shows every scope `passed` and the command has exited with code 0 (2 means something is escalated or waits for you). Open the README section "Run it on your computer" that the agents wrote, and try the app.
10. **Clean up** the story working copies in `../<repo>-worktrees/` (see [Things that go wrong](#things-that-go-wrong)).

If your computer restarts or the terminal closes mid-run, nothing is lost: run `uv run sdlc resume <run-id>`.

## During a run

Check progress with `uv run sdlc status` from `orchestrator/`: stages, stories, rounds, budget, and anything waiting for you. GitHub shows the same work as PRs and issues; turn on notifications for the repo.

| Command (from `orchestrator/`, with `uv run`) | What it does |
|---|---|
| `sdlc status` | What is running, the budget, what waits for you |
| `sdlc pause` | Finish the current agent steps, then stop. Nothing is lost |
| `sdlc stop` | Stop now. Running steps are reset and redone later |
| `sdlc resume <run-id>` | Continue a paused or escalated run (the run id is in `sdlc status`) |
| `sdlc usage --all --by agent` | Estimated usage per agent, stage or model |

Only one run works at a time. Another command is queued and starts when the current run ends.

**On a Claude subscription the dollar figures are estimates, not charges.** The real limits are your plan's 5-hour and weekly usage windows. When a limit is reached, the run pauses and continues by itself after the reset. For scale: in the original project, 27 stories of a web app used about $390 of estimated usage over several days.

## Your decisions, and how to make them

The run stops and waits for you only at these points. When one needs a developer's judgement, open Claude Code in the repo (`claude`) and ask it. It can read the code, the logs and the verdicts.

| When | What you do |
|---|---|
| **A standards PR opens** during architecture (always, labelled `owner-review`) | Merge it before the stories start. See [step 5](#run-the-sdlc-step-by-step) |
| **The first story merges** (the app's skeleton) | **The most important step:** set up the test commands. See below |
| **An issue labelled `escalation` opens**: a step failed 3 times, or an agent found a real ambiguity | Ask Claude Code: *"Explain escalation issue #N in plain words and propose a fix."* The fix is usually a clearer spec, story or config. Merge it through a PR, then `sdlc resume <run-id>` |
| **A PR labelled `owner-review` opens**: an agent proposes a change to the factory itself (orchestrator, pipeline, standards, CI workflows) | Ask Claude Code: *"Review PR #N: what does it change, why, and what is the risk?"* If you're unsure, close it: the run continues without the change |
| **A story needs an external system** that isn't `Approved` | Decide whether the app may use it (its terms, your obligations). If so, set its Status to `Approved YYYY-MM-DD` in `docs/source-register.md` through a PR you merge. Agents can never do this |
| **Infrastructure is written** (stage 6) | Set up the cloud side (`docs/end-to-end-checklist.md` section 3) and run `terraform apply` yourself. Agents only run offline checks |
| **The run stops on budget** | Raise `run_budget_usd` in `sdlc/pipeline.yaml` through a PR you merge, then `sdlc resume <run-id>` |

### Your own changes go through a pull request

The branch rules protect `main` from everyone, you included. To change a file (the spec, the test commands, the source register, a setting), ask Claude Code: *"Make this change on a new branch and open a pull request."* Then check the PR's `ci` and merge it on GitHub. Only you merge; Claude Code is blocked from merging.

### Setting up the test commands (after the first story)

The agents' code is checked by the commands in the `sdlc-commands` block of `AGENTS.md`. At the start that block holds only the orchestrator's own tests, because your app's stack doesn't exist yet. Only you can change the block, so agents can't weaken the checks on their own work.

1. Wait until the first scaffold story has merged (the app builds), then run `uv run sdlc pause`. Stories that start before your change keep the old checks, so pause promptly.
2. Ask Claude Code: *"Read the architecture and the code on main, and propose the build, lint and test commands for the `sdlc-commands` block in AGENTS.md. Each command must pass on main. Follow the rules above the block."*
3. Ask it to run each command from the repo root and show you that it passes, then to open a pull request with the change. Merge it once `ci` is green.
4. `uv run sdlc resume <run-id>`.

If you skip this, stories still merge, but they are checked only by CI and the reviewers, not by your app's tests.

## How automatic can it be?

**Automatic already:** all planning, coding, testing and reviewing; merging story PRs; retrying failed checks (up to 3 rounds); pausing and continuing at usage limits; recording every decision.

**Fewer stops, by deciding upfront:**

| Decide before the run | Saves you |
|---|---|
| Approve every external system in `docs/source-register.md` and name them in the spec | Mid-run approvals |
| A complete spec, with constraints and an "Open questions" section | Most escalations |
| `max_parallel: 1` | Merge conflicts, and ADR-number clashes between stories |
| A generous `run_budget_usd` | Budget stops |
| No public hosting yet: remove the `infra` stage from `sdlc/pipeline.yaml` (the block from `- id: infra` to the next `- id:`) before the run, and run the app on your computer | All cloud setup and `terraform apply` |

**Always yours:** what to build (the spec), legal and money decisions (external systems, cloud accounts), the test commands, and the final word when the agents are stuck. These stay with a person on purpose: they are the checks the agents can't be trusted to set for themselves.

## After the first version

- **A new feature or a bug fix:** open a GitHub issue (written by you, the owner) with a short description and this block:

  ````markdown
  ```yaml
  depends_on: []                  # stories that must be merged first, usually empty
  touches: [web/src/]             # folders or files the change may touch
  sources: []                     # external domains it calls; each must be Approved
  acceptance:
    - The order page shows the total including VAT
  ```
  ````

  Then run `uv run sdlc story <issue-number>` (or `sdlc fix <issue-number>` for a bug). Not sure what to put in `touches`? Ask Claude Code to fill in the block from your description.
- **A bigger change of direction:** update `docs/initial-spec.md` and run `/bmad-correct-course` in Claude Code. It updates the PRD, architecture and stories to match.
- **Seeing the app:** the README section "Run it on your computer" that the agents write (requirement F-RUN in the spec template).

## Things that go wrong

| Symptom | What to do |
|---|---|
| `sdlc resume` refuses: the pipeline changed | Changes to `sdlc/pipeline.yaml` steps apply only to new runs. Merge them between runs |
| Two stories created the same ADR number; a PR conflicts and escalates | Ask Claude Code to renumber the newer ADR on that branch, then `sdlc resume <run-id>`. `max_parallel: 1` avoids it |
| A "learn" step escalates after a rebase conflict | Ask Claude Code to explain the escalation. Learn steps only update docs, so the usual fix is to rebase the learn branch onto `main` and keep `main`'s version where they conflict. Then `sdlc resume <run-id>` |
| A PR never gets a `ci` check | Actions is off for the repo or the organisation (setup step 8) |
| The disk fills up | Each story has a working copy in `../<repo>-worktrees/` (a few hundred MB). Remove finished ones with `git worktree remove <path>`, then `git worktree prune` |
| A check fails although nothing is wrong | Don't run broad clean-up commands (`pkill`, stopping build daemons) while a run is live: the checks run in the background |
| Claude Code refuses a harmless command | The guardrail reads commands as text, so a command that merely mentions `terraform apply` or an unapproved domain is blocked. Ask it to use a script file |

## Reference

| What | Where |
|---|---|
| All tools, accounts and credentials, up to a deployed app | `docs/end-to-end-checklist.md` |
| The design: stages, agents, guardrails, your role | `docs/automation-plan.md` |
| Agent rules, with IDs | `docs/standards/` |
| Instructions every agent reads, and every orchestrator command and setting | `AGENTS.md` |
| The agents | `.claude/agents/` (custom), `_bmad/custom/*.toml` (BMAD agents) |
| The orchestrator | `orchestrator/`; stage table `sdlc/pipeline.yaml`; prompts `sdlc/prompts/` |
| Decisions | `docs/adr/` (the factory's own: 0001–0005, 0019, 0021–0025; yours start at 0026) |
| Plans and run history | `_bmad-output/` |

The orchestrator's design document (`_bmad-output/planning-artifacts/architecture/architecture-orchestrator-2026-11-16/`) and the factory's ADRs are kept as written, so some mention the original project's retailers.

**Updating BMAD:** run `npx bmad-method install`, then `python3 scripts/apply-persona-names.py` to restore the agent names.
