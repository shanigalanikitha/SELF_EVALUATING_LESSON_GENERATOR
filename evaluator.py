import time

from langchain_groq import ChatGroq

from config import GROQ_API_KEY, MODEL_NAME
from models import EvaluationResult
from prompts import (
    EVALUATOR_SYSTEM_PROMPT,
    EVALUATOR_USER_PROMPT,
)


def get_structured_evaluator():
    """
    Create the Groq evaluator client only when needed.
    """

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Add it to Streamlit Cloud Secrets or the local .env file."
        )

    evaluator_llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model=MODEL_NAME,
        temperature=0,
    )

    return evaluator_llm.with_structured_output(
        EvaluationResult
    )


def evaluate_with_retry(
    messages,
    max_attempts: int = 3,
):
    """
    Run structured evaluation with automatic retry handling
    for temporary rate-limit errors.
    """

    structured_evaluator = get_structured_evaluator()

    for attempt_number in range(1, max_attempts + 1):

        try:
            return structured_evaluator.invoke(
                messages
            )

        except Exception as error:
            error_text = str(error).lower()

            is_rate_limit = (
                "429" in error_text
                or "rate_limit" in error_text
                or "rate limit" in error_text
            )

            if not is_rate_limit:
                raise

            if attempt_number == max_attempts:
                raise

            time.sleep(25)


def evaluate_lesson(
    topic: str,
    target_audience: str,
    lesson: str,
) -> EvaluationResult:
    """
    Evaluate the lesson against all six mandatory
    hard PASS/FAIL quality dimensions.
    """

    user_prompt = EVALUATOR_USER_PROMPT.format(
        topic=topic,
        target_audience=target_audience,
        lesson=lesson,
    )

    result = evaluate_with_retry(
        [
            (
                "system",
                EVALUATOR_SYSTEM_PROMPT,
            ),
            (
                "human",
                user_prompt,
            ),
        ]
    )

    # Enforce the hard-pass rule in Python too.
    has_failure = any(
        check.status == "FAIL"
        for check in result.checks
    )

    if has_failure:
        result.overall_status = "FAIL"
    else:
        result.overall_status = "PASS"

    return result