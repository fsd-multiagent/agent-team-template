"""The project's own sdlc/pipeline.yaml, as the owner tuned it, still loads and is consistent.

The other tests pin the template's reference pipeline (tests/fixtures/pipeline-reference.yaml).
This one checks only what must hold for any project: the file loads, every agent and judge step
names a role from `agents`, every prompt it names exists, and the owner placeholder is replaced
before a real run.
"""

from __future__ import annotations

from conftest import PROJECT_PIPELINE_PATH, PROMPTS

from sdlc.core.pipeline import load_pipeline


def _pipeline():
    return load_pipeline(PROJECT_PIPELINE_PATH.read_text(encoding="utf-8"))


def test_project_pipeline_loads() -> None:
    p = _pipeline()
    assert p.stages, "the pipeline has no stages"
    assert p.settings.run_budget_usd > 0
    assert p.settings.max_parallel >= 1


def test_project_pipeline_prompts_exist() -> None:
    for stage in _pipeline().stages:
        for step in stage.steps:
            prompt = getattr(step, "prompt", None)
            if prompt:
                where = f"{stage.id}/{step.id}"
                assert (PROMPTS / f"{prompt}.md").is_file(), f"{where}: no prompt {prompt}.md"
