import time

from langchain_groq import ChatGroq

from config import GROQ_API_KEY, MODEL_NAME
from prompts import GENERATOR_SYSTEM_PROMPT, GENERATOR_USER_PROMPT


def get_generator_llm():
    """
    Create the Groq generator client only when needed.
    """

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Add it to Streamlit Cloud Secrets or the local .env file."
        )

    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=MODEL_NAME,
        temperature=0.4,
    )


def invoke_with_retry(messages, max_attempts: int = 3):
    """
    Call the generator LLM with retry handling
    for temporary rate-limit errors.
    """

    llm = get_generator_llm()

    for attempt_number in range(1, max_attempts + 1):

        try:
            return llm.invoke(messages)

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


def generate_lesson(
    topic: str,
    target_audience: str,
    memory_feedback: list[str],
    failed_reasons: list[str],
    improvement_instructions: list[str],
    attempt: int,
    force_bad_first_attempt: bool = False,
) -> str:
    """
    Generate or regenerate a beginner lesson.

    Demo mode:
    force_bad_first_attempt=True intentionally creates
    a poor first lesson so the evaluator can reject it
    and trigger regeneration.
    """

    if force_bad_first_attempt and attempt == 1:
        return """
# Introduction to RAG

RAG means Retrieval-Augmented Generation.

RAG permanently stores all retrieved information
inside the LLM's trained parameters.

It guarantees that every answer produced by the AI
is always correct.

The system uses embeddings, ANN indexes,
semantic vectors, and latent representations.

RAG is useful for AI applications.
""".strip()

    memory_text = (
        "\n".join(
            f"- {item}"
            for item in memory_feedback
        )
        if memory_feedback
        else "No previous memory available."
    )

    failure_text = (
        "\n".join(
            f"- {item}"
            for item in failed_reasons
        )
        if failed_reasons
        else "No previous failures. This is the initial generation."
    )

    improvement_text = (
        "\n".join(
            f"- {item}"
            for item in improvement_instructions
        )
        if improvement_instructions
        else "No retry instructions."
    )

    user_prompt = GENERATOR_USER_PROMPT.format(
        topic=topic,
        target_audience=target_audience,
        memory_feedback=memory_text,
        failed_reasons=failure_text,
        improvement_instructions=improvement_text,
        attempt=attempt,
    )

    response = invoke_with_retry(
        [
            ("system", GENERATOR_SYSTEM_PROMPT),
            ("human", user_prompt),
        ]
    )

    return response.content.strip()