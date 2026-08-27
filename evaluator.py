import json
import time

from langchain_groq import ChatGroq

from config import GROQ_API_KEY, MODEL_NAME
from models import EvaluationResult
from prompts import (
    EVALUATOR_SYSTEM_PROMPT,
    EVALUATOR_USER_PROMPT,
)


def get_evaluator_llm():
    """
    Create the Groq evaluator client only when needed.
    """

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Add it to Streamlit Cloud Secrets or the local .env file."
        )

    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=MODEL_NAME,
        temperature=0,
        model_kwargs={
            "response_format": {
                "type": "json_object"
            }
        },
    )


def evaluate_with_retry(
    messages,
    max_attempts: int = 3,
):
    """
    Run evaluation with retry handling for temporary
    provider rate-limit errors.
    """

    evaluator_llm = get_evaluator_llm()

    for attempt_number in range(1, max_attempts + 1):

        try:
            return evaluator_llm.invoke(messages)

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
    Evaluate the generated lesson using the six mandatory
    hard PASS/FAIL criteria.
    """

    user_prompt = EVALUATOR_USER_PROMPT.format(
        topic=topic,
        target_audience=target_audience,
        lesson=lesson,
    )

    response = evaluate_with_retry(
        [
            (
                "system",
                EVALUATOR_SYSTEM_PROMPT
                + """

IMPORTANT JSON OUTPUT RULE:
Return ONLY one valid JSON object.
Do not include markdown.
Do not include ```json code fences.
Do not include explanations before or after the JSON.

The JSON must follow exactly this structure:

{
  "checks": [
    {
      "criterion": "string",
      "weight": 25,
      "status": "PASS",
      "reason": "string"
    }
  ],
  "overall_status": "PASS",
  "failed_reasons": [],
  "improvement_instructions": []
}

The checks array must contain exactly six rubric checks.
"""
            ),
            (
                "human",
                user_prompt,
            ),
        ]
    )

    raw_content = response.content.strip()

    try:
        parsed_data = json.loads(raw_content)

    except json.JSONDecodeError as error:
        raise ValueError(
            "Evaluator returned invalid JSON."
        ) from error

    result = EvaluationResult.model_validate(
        parsed_data
    )

    # Hard PASS rule enforced in Python.
    has_failure = any(
        check.status == "FAIL"
        for check in result.checks
    )

    if has_failure:
        result.overall_status = "FAIL"
    else:
        result.overall_status = "PASS"

    return result