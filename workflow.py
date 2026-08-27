import json
import os
from typing import Literal

from langgraph.graph import StateGraph, END

from config import MAX_RETRIES, TARGET_AUDIENCE
from generator import generate_lesson
from evaluator import evaluate_lesson
from memory import (
    load_memory,
    save_evaluation_history,
    update_memory_from_failures,
)
from models import WorkflowState, RejectionEntry


OUTPUT_DIR = "outputs"

FINAL_LESSON_FILE = os.path.join(
    OUTPUT_DIR,
    "final_lesson.md"
)

REJECTION_LOG_FILE = os.path.join(
    OUTPUT_DIR,
    "rejection_log.json"
)


def load_memory_node(state: WorkflowState) -> dict:
    """
    Load persistent feedback learned from previous runs.
    """

    memory_feedback = load_memory()

    return {
        "memory_feedback": memory_feedback
    }


def generate_node(state: WorkflowState) -> dict:
    """
    Generate the first lesson or regenerate it using
    feedback from the previous failed evaluation.
    """

    failed_reasons = []
    improvement_instructions = []

    if state.evaluation is not None:
        failed_reasons = (
            state.evaluation.failed_reasons
        )

        improvement_instructions = (
            state.evaluation.improvement_instructions
        )

    lesson = generate_lesson(
        topic=state.topic,
        target_audience=TARGET_AUDIENCE,
        memory_feedback=state.memory_feedback,
        failed_reasons=failed_reasons,
        improvement_instructions=improvement_instructions,
        attempt=state.attempt,
        force_bad_first_attempt=(
            state.force_bad_first_attempt
        ),
    )

    return {
        "lesson": lesson
    }


def evaluate_node(state: WorkflowState) -> dict:
    """
    Evaluate the generated lesson using all six
    mandatory hard PASS/FAIL rubric dimensions.
    """

    evaluation = evaluate_lesson(
        topic=state.topic,
        target_audience=TARGET_AUDIENCE,
        lesson=state.lesson,
    )

    history_entry = {
        "topic": state.topic,
        "attempt": state.attempt,
        "overall_status": (
            evaluation.overall_status
        ),
        "checks": [
            check.model_dump()
            for check in evaluation.checks
        ],
        "failed_reasons": (
            evaluation.failed_reasons
        ),
        "improvement_instructions": (
            evaluation.improvement_instructions
        ),
    }

    save_evaluation_history(
        history_entry
    )

    return {
        "evaluation": evaluation
    }


def process_evaluation_node(
    state: WorkflowState
) -> dict:
    """
    Process the evaluator result.

    If PASS:
    - mark workflow as PASSED

    If FAIL:
    - record rejection
    - update persistent memory
    - retry if retry limit is not reached
    """

    if state.evaluation is None:
        return {}

    if state.evaluation.overall_status == "PASS":
        return {
            "final_status": "PASSED"
        }

    rejection_entry = RejectionEntry(
        attempt=state.attempt,
        lesson=state.lesson,
        failed_reasons=(
            state.evaluation.failed_reasons
        ),
        improvement_instructions=(
            state.evaluation.improvement_instructions
        ),
    )

    updated_rejection_log = list(
        state.rejection_log
    )

    updated_rejection_log.append(
        rejection_entry
    )

    update_memory_from_failures(
        state.evaluation.failed_reasons
    )

    # MAX_RETRIES = 2 means:
    # Attempt 1 = initial generation
    # Attempt 2 = retry 1
    # Attempt 3 = retry 2
    #
    # After attempt 3, the workflow must stop.
    if state.attempt >= MAX_RETRIES + 1:
        return {
            "rejection_log": updated_rejection_log,
            "final_status": "MAX_RETRIES_REACHED"
        }

    return {
        "rejection_log": updated_rejection_log,
        "attempt": state.attempt + 1
    }


def route_after_evaluation(
    state: WorkflowState,
) -> Literal["retry", "finish"]:
    """
    Decide whether the workflow should regenerate
    or terminate.
    """

    if state.final_status == "PASSED":
        return "finish"

    if (
        state.final_status
        == "MAX_RETRIES_REACHED"
    ):
        return "finish"

    return "retry"


def save_outputs(
    state: WorkflowState
) -> dict:
    """
    Save:
    - final lesson
    - rejection log
    """

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    with open(
        FINAL_LESSON_FILE,
        "w",
        encoding="utf-8"
    ) as file:
        file.write(
            state.lesson
        )

    rejection_data = [
        entry.model_dump()
        for entry in state.rejection_log
    ]

    with open(
        REJECTION_LOG_FILE,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            rejection_data,
            file,
            indent=2,
            ensure_ascii=False,
        )

    return {}


builder = StateGraph(
    WorkflowState
)

builder.add_node(
    "load_memory",
    load_memory_node
)

builder.add_node(
    "generate",
    generate_node
)

builder.add_node(
    "evaluate",
    evaluate_node
)

builder.add_node(
    "process_evaluation",
    process_evaluation_node
)

builder.add_node(
    "save_outputs",
    save_outputs
)


builder.set_entry_point(
    "load_memory"
)


builder.add_edge(
    "load_memory",
    "generate"
)

builder.add_edge(
    "generate",
    "evaluate"
)

builder.add_edge(
    "evaluate",
    "process_evaluation"
)


builder.add_conditional_edges(
    "process_evaluation",
    route_after_evaluation,
    {
        "retry": "generate",
        "finish": "save_outputs",
    },
)


builder.add_edge(
    "save_outputs",
    END
)


lesson_workflow = builder.compile()


def run_workflow(
    topic: str,
    force_bad_first_attempt: bool = False,
) -> WorkflowState:
    """
    Run the complete self-evaluating lesson workflow.

    force_bad_first_attempt=False
        Normal production-style workflow.

    force_bad_first_attempt=True
        Demonstration mode used to intentionally create
        a poor first lesson so that evaluator rejection
        and regeneration can be shown.
    """

    initial_state = WorkflowState(
        topic=topic,
        force_bad_first_attempt=(
            force_bad_first_attempt
        ),
    )

    result = lesson_workflow.invoke(
        initial_state
    )

    return WorkflowState(
        **result
    )