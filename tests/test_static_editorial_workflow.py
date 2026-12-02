from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_external_model_reviewer_is_not_part_of_the_repository():
    assert not (ROOT / "tools" / "ai_content_review.py").exists()
    assert not (ROOT / "schemas" / "ai-review-proposal.schema.json").exists()
    assert not (ROOT / "tools" / "argo_engine.py").exists()


def test_build_and_quality_gate_do_not_depend_on_editorial_services():
    build = (ROOT / "tools" / "build.py").read_text(encoding="utf-8")
    quality_gate = (ROOT / "tools" / "check_all.py").read_text(encoding="utf-8")
    runtime = (ROOT / "js" / "main.js").read_text(encoding="utf-8")
    lesson_builder = (ROOT / "tools" / "build_lessons.py").read_text(encoding="utf-8")

    for source in (build, quality_gate, runtime, lesson_builder):
        assert "ai_content_review" not in source
        assert "NAIRA_LLM_" not in source
        assert "/chat/completions" not in source
        assert "ArgoTranslator" not in source
        assert "--engine" not in source


def test_documented_build_and_validation_commands_are_local_and_static():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    workflow = (ROOT / "docs" / "STATIC_EDITORIAL_WORKFLOW.md").read_text(encoding="utf-8")

    assert "python -m tools.build ." in readme
    assert "python -m tools.check_all ." in readme
    assert "No se requiere" in workflow
    assert "no realizar traducción aproximada" in workflow


def test_multilingual_build_is_documented_without_an_editorial_service():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "data/multilingual-content.json" in readme
    assert "NAIRA_LLM_" not in readme
