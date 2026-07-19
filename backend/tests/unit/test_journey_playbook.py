"""Unit tests for the JourneyPlaybookService."""

from __future__ import annotations

from app.services.journey_playbook import JourneyPlaybookService


def _service() -> JourneyPlaybookService:
    return JourneyPlaybookService()


# ── work_in_germany playbook ──────────────────────────────────────────────────


def test_work_in_germany_initial_step() -> None:
    """No facts, no completed steps → first step (check_permit_type)."""
    progress = _service().compute_progress("work_in_germany", {}, [])
    assert progress.current_step == "check_permit_type"
    assert progress.completed_steps == []


def test_work_in_germany_advances_when_job_offer_present() -> None:
    """has_job_offer completes check_permit_type → next step is check_citizenship."""
    progress = _service().compute_progress("work_in_germany", {"has_job_offer": True}, [])
    assert progress.current_step == "check_citizenship"
    assert progress.completed_steps == ["check_permit_type"]


def test_work_in_germany_eu_citizen_shorter_playbook() -> None:
    """EU citizen: only check_permit_type + check_citizenship (freedom of movement)."""
    progress = _service().compute_progress(
        "work_in_germany",
        {"has_job_offer": True, "citizenship_group": "eu_citizen"},
        [],
        "eu_citizen",
    )
    assert progress.current_step is None
    assert progress.completed_steps == ["check_permit_type", "check_citizenship"]


def test_work_in_germany_non_eu_full_playbook() -> None:
    """Non-EU: full process with qualifications + language."""
    progress = _service().compute_progress(
        "work_in_germany",
        {"has_job_offer": True, "citizenship_group": "non_eu"},
        [],
        "non_eu",
    )
    assert progress.current_step == "check_qualifications"
    assert progress.completed_steps == ["check_permit_type", "check_citizenship"]


def test_work_in_germany_all_steps_complete_non_eu() -> None:
    """All facts present → current_step is None (journey complete)."""
    progress = _service().compute_progress(
        "work_in_germany",
        {
            "has_job_offer": True,
            "citizenship_group": "non_eu",
            "qualification_recognized": True,
            "language_level": "B1",
        },
        [],
        "non_eu",
    )
    assert progress.current_step is None
    assert progress.completed_steps == [
        "check_permit_type",
        "check_citizenship",
        "check_qualifications",
        "check_language",
    ]


def test_work_in_germany_partial_existing_completed() -> None:
    """Starting with some completed steps picks up at the right place."""
    progress = _service().compute_progress(
        "work_in_germany",
        {"has_job_offer": True, "citizenship_group": "non_eu"},
        ["check_permit_type"],
        "non_eu",
    )
    assert progress.current_step == "check_qualifications"
    assert progress.completed_steps == ["check_permit_type", "check_citizenship"]


def test_work_in_germany_fact_removed_regression() -> None:
    """If a fact is removed, the step reverts to incomplete."""
    progress = _service().compute_progress(
        "work_in_germany",
        {},  # has_job_offer was previously set but now missing
        ["check_permit_type", "check_citizenship"],
    )
    assert progress.current_step == "check_permit_type"
    assert progress.completed_steps == []


def test_work_in_germany_unknown_citizenship_uses_default() -> None:
    """Unknown citizenship falls back to the unknown playbook."""
    progress = _service().compute_progress(
        "work_in_germany",
        {"has_job_offer": True},
        [],
        "unknown",
    )
    assert progress.current_step == "check_citizenship"
    assert progress.completed_steps == ["check_permit_type"]


# ── relocate_to_germany playbook ──────────────────────────────────────────────


def test_relocate_initial_step() -> None:
    progress = _service().compute_progress("relocate_to_germany", {}, [])
    assert progress.current_step == "check_purpose"


def test_relocate_advances_non_eu() -> None:
    """Non-EU: full process with financial + documents."""
    progress = _service().compute_progress(
        "relocate_to_germany",
        {"relocation_purpose": "family_reunification", "citizenship_group": "non_eu"},
        [],
        "non_eu",
    )
    assert progress.current_step == "check_financial"
    assert progress.completed_steps == ["check_purpose", "check_citizenship"]


def test_relocate_eu_citizen_shorter_playbook() -> None:
    """EU citizen: only check_purpose + check_citizenship."""
    progress = _service().compute_progress(
        "relocate_to_germany",
        {"relocation_purpose": "work", "citizenship_group": "eu_citizen"},
        [],
        "eu_citizen",
    )
    assert progress.current_step is None
    assert progress.completed_steps == ["check_purpose", "check_citizenship"]


def test_relocate_financial_and_documents_non_eu() -> None:
    """Non-EU: full completion with financial + documents."""
    progress = _service().compute_progress(
        "relocate_to_germany",
        {
            "relocation_purpose": "work",
            "citizenship_group": "non_eu",
            "financial_means": True,
            "documents_ready": True,
        },
        [],
        "non_eu",
    )
    assert progress.current_step is None
    assert "check_documents" in progress.completed_steps


# ── study_in_germany playbook ─────────────────────────────────────────────────


def test_study_initial_step() -> None:
    progress = _service().compute_progress("study_in_germany", {}, [])
    assert progress.current_step == "check_citizenship"


def test_study_advances_non_eu() -> None:
    """Non-EU: full process with financial."""
    progress = _service().compute_progress(
        "study_in_germany",
        {"citizenship_group": "non_eu", "admission_letter": True},
        [],
        "non_eu",
    )
    assert progress.current_step == "check_financial"


def test_study_eu_citizen_shorter_playbook() -> None:
    """EU citizen: no financial step needed."""
    progress = _service().compute_progress(
        "study_in_germany",
        {"citizenship_group": "eu_citizen", "admission_letter": True},
        [],
        "eu_citizen",
    )
    assert progress.current_step == "check_health_insurance"


def test_study_eu_citizen_all_complete() -> None:
    """EU citizen: admission + insurance → complete."""
    progress = _service().compute_progress(
        "study_in_germany",
        {
            "citizenship_group": "eu_citizen",
            "admission_letter": True,
            "health_insurance": True,
        },
        [],
        "eu_citizen",
    )
    assert progress.current_step is None
    assert progress.completed_steps == [
        "check_citizenship",
        "check_admission",
        "check_health_insurance",
    ]


def test_study_non_eu_all_complete() -> None:
    """Non-EU: admission + financial + insurance → complete."""
    progress = _service().compute_progress(
        "study_in_germany",
        {
            "citizenship_group": "non_eu",
            "admission_letter": True,
            "financial_means": True,
            "health_insurance": True,
        },
        [],
        "non_eu",
    )
    assert progress.current_step is None
    assert progress.completed_steps == [
        "check_citizenship",
        "check_admission",
        "check_financial",
        "check_health_insurance",
    ]


# ── Edge cases ────────────────────────────────────────────────────────────────


def test_none_journey_type_returns_empty() -> None:
    progress = _service().compute_progress(None, {}, [])
    assert progress.current_step is None
    assert progress.completed_steps == []


def test_unknown_journey_type_returns_empty() -> None:
    progress = _service().compute_progress("other", {}, [])
    assert progress.current_step is None
    assert progress.completed_steps == []


def test_empty_facts_no_crash() -> None:
    progress = _service().compute_progress("work_in_germany", None, None)
    assert progress.current_step == "check_permit_type"
    assert progress.completed_steps == []


def test_model_is_frozen() -> None:
    progress = _service().compute_progress("work_in_germany", {}, [])
    assert progress.model_config.get("frozen") is True


def test_get_playbook_steps_work_eu() -> None:
    steps = _service().get_playbook_steps("work_in_germany", "eu_citizen")
    assert steps == ["check_permit_type", "check_citizenship"]


def test_get_playbook_steps_work_non_eu() -> None:
    steps = _service().get_playbook_steps("work_in_germany", "non_eu")
    assert steps == [
        "check_permit_type",
        "check_citizenship",
        "check_qualifications",
        "check_language",
    ]


def test_get_playbook_steps_none() -> None:
    steps = _service().get_playbook_steps(None)
    assert steps == []


def test_get_playbook_steps_unknown() -> None:
    steps = _service().get_playbook_steps("other")
    assert steps == []


def test_get_playbook_steps_defaults_to_unknown() -> None:
    """Unknown citizenship falls back to the unknown playbook."""
    steps = _service().get_playbook_steps("work_in_germany", None)
    assert steps == ["check_permit_type", "check_citizenship"]
