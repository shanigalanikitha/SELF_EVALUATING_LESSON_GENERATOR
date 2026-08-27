import os
import streamlit as st


# Load GROQ_API_KEY from Streamlit Cloud secrets
# before importing the workflow and ChatGroq.
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass


from config import DEFAULT_TOPIC
from workflow import run_workflow


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Self-Evaluating Lesson Generator",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# GLOBAL CSS
# ============================================================

st.html(
    """
    <style>

    .stApp {
        background:
            radial-gradient(circle at top left, rgba(59, 130, 246, 0.10), transparent 32%),
            radial-gradient(circle at top right, rgba(124, 58, 237, 0.10), transparent 30%),
            linear-gradient(180deg, #f8fbff 0%, #f5f7fb 100%);
    }

    .block-container {
        max-width: 1450px;
        padding-top: 0.5rem;
        padding-bottom: 3rem;
    }

    header[data-testid="stHeader"] {
        display: none;
    }

    div[data-testid="stToolbar"] {
        display: none;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    h1, h2, h3 {
        font-family: "Segoe UI", Arial, sans-serif;
    }


    /* HERO */

    .hero-card {
        background: linear-gradient(
            135deg,
            #0f172a 0%,
            #1e3a8a 48%,
            #4f46e5 100%
        );

        border-radius: 24px;
        padding: 34px 38px;
        margin-bottom: 26px;

        box-shadow:
            0 18px 45px rgba(15, 23, 42, 0.18);
    }

    .hero-heading {
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 40px;
        line-height: 1.15;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 10px;
    }

    .hero-description {
        font-family: "Segoe UI", Arial, sans-serif;
        color: #dbeafe;
        font-size: 18px;
        line-height: 1.7;
        max-width: 1050px;
    }


    /* INPUT AREA */

    .input-heading {
        color: #172554;
        font-size: 25px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .input-description {
        color: #64748b;
        font-size: 15px;
        margin-bottom: 10px;
    }

    div[data-testid="stTextInput"] input {
        background: white;
        color: #0f172a;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        min-height: 48px;
        font-size: 15px;
    }

    div[data-testid="stTextInput"] label {
        font-weight: 700;
        color: #172554;
    }

    div[data-testid="stCheckbox"] label {
        font-weight: 650;
        color: #334155;
    }


    /* BUTTON */

    .stButton > button {
        width: 100%;
        background: linear-gradient(
            90deg,
            #2563eb,
            #4f46e5
        );

        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.78rem 1rem;
        font-weight: 800;

        box-shadow:
            0 7px 18px rgba(79, 70, 229, 0.25);
    }

    .stButton > button:hover {
        background: linear-gradient(
            90deg,
            #1d4ed8,
            #4338ca
        );

        color: white;
        border: none;
    }


    /* SECTION HEADINGS */

    .section-heading {
        font-size: 27px;
        font-weight: 800;
        color: #172554;
        margin-top: 15px;
        margin-bottom: 5px;
    }

    .section-description {
        color: #64748b;
        font-size: 15px;
        margin-bottom: 22px;
    }


    /* WORKFLOW CARDS */

    .workflow-card {
        background: rgba(255, 255, 255, 0.97);
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        padding: 22px;
        min-height: 185px;

        box-shadow:
            0 8px 22px rgba(15, 23, 42, 0.06);
    }

    .workflow-number {
        display: inline-flex;
        align-items: center;
        justify-content: center;

        width: 38px;
        height: 38px;

        border-radius: 11px;

        background: linear-gradient(
            135deg,
            #2563eb,
            #4f46e5
        );

        color: white;
        font-size: 16px;
        font-weight: 800;
        margin-bottom: 14px;
    }

    .workflow-title {
        font-size: 21px;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 8px;
    }

    .workflow-text {
        color: #64748b;
        font-size: 14px;
        line-height: 1.65;
    }


    /* SUMMARY CARDS */

    .summary-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        padding: 21px;

        box-shadow:
            0 7px 20px rgba(15, 23, 42, 0.06);
    }

    .summary-label {
        color: #64748b;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.7px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .summary-value {
        color: #0f172a;
        font-size: 25px;
        font-weight: 800;
    }


    /* STATUS */

    .status-pass {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
        border-radius: 999px;
        padding: 8px 16px;
        font-size: 14px;
        font-weight: 800;
    }

    .status-fail {
        display: inline-block;
        background: #fee2e2;
        color: #991b1b;
        border: 1px solid #fca5a5;
        border-radius: 999px;
        padding: 8px 16px;
        font-size: 14px;
        font-weight: 800;
    }


    /* EVALUATION */

    .evaluation-pass {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-left: 6px solid #22c55e;
        border-radius: 15px;
        padding: 17px 19px;
        margin-bottom: 13px;
    }

    .evaluation-fail {
        background: #fef2f2;
        border: 1px solid #fecaca;
        border-left: 6px solid #ef4444;
        border-radius: 15px;
        padding: 17px 19px;
        margin-bottom: 13px;
    }

    .evaluation-title {
        color: #0f172a;
        font-size: 16px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .evaluation-reason {
        color: #475569;
        font-size: 14px;
        line-height: 1.6;
    }


    /* REJECTION + MEMORY */

    .rejection-header {
        background: linear-gradient(
            135deg,
            #fff7ed,
            #ffedd5
        );

        border: 1px solid #fdba74;
        border-radius: 15px;
        padding: 15px 18px;
        margin-bottom: 14px;
        color: #9a3412;
        font-size: 17px;
        font-weight: 800;
    }

    .memory-card {
        background: linear-gradient(
            135deg,
            #f5f3ff,
            #eef2ff
        );

        border: 1px solid #c4b5fd;
        border-radius: 15px;
        padding: 15px 17px;
        margin-bottom: 11px;
        color: #3730a3;
        font-size: 14px;
        font-weight: 600;
        line-height: 1.6;
    }


    /* SIDEBAR */

    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #081323 0%,
            #111c44 58%,
            #1e1b4b 100%
        );
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }

    .sidebar-title {
        color: white;
        font-size: 22px;
        font-weight: 800;
        margin-bottom: 18px;
    }

    .learner-card {
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.22);
        border-radius: 17px;
        padding: 18px;
        margin-top: 12px;

        box-shadow:
            0 7px 20px rgba(0, 0, 0, 0.12);
    }

    .learner-heading {
        color: #bfdbfe;
        font-size: 17px;
        font-weight: 800;
        margin-bottom: 14px;
    }

    .learner-item {
        color: #ffffff;
        font-size: 14px;
        line-height: 1.9;
    }

    .sidebar-info-card {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.18);
        border-radius: 15px;
        padding: 16px;
        margin-top: 15px;
        color: #e2e8f0;
        font-size: 13px;
        line-height: 1.7;
    }


    /* FOOTER */

    .footer {
        margin-top: 42px;
        padding-top: 18px;
        border-top: 1px solid #e2e8f0;
        text-align: center;
        color: #64748b;
        font-size: 13px;
        line-height: 1.8;
    }

    </style>
    """
)


# ============================================================
# SESSION STATE
# ============================================================

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None


# ============================================================
# SIDEBAR - ONLY INFORMATION
# ============================================================

with st.sidebar:

    st.html(
        """
        <div class="sidebar-title">
            🎓 Learner Profile
        </div>
        """
    )

    st.html(
        """
        <div class="learner-card">

            <div class="learner-heading">
                🎯 Target Learner
            </div>

            <div class="learner-item">
                🎓 12th-grade graduate from India
            </div>

            <div class="learner-item">
                📖 Limited English vocabulary
            </div>

            <div class="learner-item">
                🌐 Non-English-medium background
            </div>

            <div class="learner-item">
                🚀 Starting an AI career
            </div>

            <div class="learner-item">
                🌱 Assumes zero prior knowledge
            </div>

        </div>
        """
    )

    st.html(
        """
        <div class="sidebar-info-card">
            <strong>System Goal</strong><br><br>
            Generate a beginner lesson, evaluate it using strict
            quality checks, improve failed content, and keep
            reusable feedback across runs.
        </div>
        """
    )


# ============================================================
# HERO
# ============================================================

st.html(
    """
    <div class="hero-card">

        <div class="hero-heading">
            ✨ Self-Evaluating Lesson Generator
        </div>

        <div class="hero-description">
            An agentic GenAI system that creates beginner-friendly
            learning content, evaluates its own quality, improves
            failed lessons, and learns from feedback across runs.
        </div>

    </div>
    """
)


# ============================================================
# MAIN INPUT AREA
# ============================================================

st.html(
    """
    <div class="input-heading">
        🚀 Generate a Lesson
    </div>

    <div class="input-description">
        Enter a lesson topic and run the complete generate → evaluate →
        improve workflow.
    </div>
    """
)


input_col, demo_col = st.columns(
    [3, 1],
    gap="large",
)

with input_col:

    topic = st.text_input(
        "Lesson Topic",
        value=DEFAULT_TOPIC,
        help="Enter the topic that should be taught to the beginner learner.",
    )


with demo_col:

    st.markdown("")

    force_bad_first_attempt = st.checkbox(
        "Demo evaluator rejection",
        value=False,
        help=(
            "Creates an intentionally poor first lesson so the "
            "evaluator can detect errors and trigger regeneration."
        ),
    )


button_col1, button_col2, button_col3 = st.columns(
    [2.2, 1.6, 2.2]
)

with button_col2:
    run_button = st.button(
        "🚀 Generate & Evaluate Lesson",
        use_container_width=True,
    )


# ============================================================
# RUN WORKFLOW
# ============================================================

if run_button:

    if not topic.strip():

        st.warning(
            "⚠️ Please enter a lesson topic before running the workflow."
        )

    else:

        st.session_state.workflow_result = None

        with st.spinner(
            "Generating lesson, evaluating quality and improving the result..."
        ):

            try:

                result = run_workflow(
                    topic=topic.strip(),
                    force_bad_first_attempt=force_bad_first_attempt,
                )

                st.session_state.workflow_result = result

            except Exception as error:

                error_text = str(error).lower()

                if (
                    "429" in error_text
                    or "rate_limit" in error_text
                    or "rate limit" in error_text
                ):

                    st.warning(
                        "⏳ The AI service is temporarily rate-limited. "
                        "Please wait around 20–30 seconds and try again."
                    )

                else:

                    st.error(
                        "⚠️ The workflow could not complete successfully."
                    )

                    with st.expander("View technical error"):
                        st.code(str(error))


result = st.session_state.workflow_result

# ============================================================
# BEFORE WORKFLOW RUN
# ============================================================

if result is None:

    st.html(
        """
        <div class="section-heading">
            🧭 How the System Works
        </div>

        <div class="section-description">
            The workflow follows a generate → evaluate → improve → learn cycle.
        </div>
        """
    )

    col1, col2, col3, col4 = st.columns(
        4,
        gap="medium",
    )


    with col1:

        st.html(
            """
            <div class="workflow-card">

                <div class="workflow-number">1</div>

                <div class="workflow-title">
                    Generate
                </div>

                <div class="workflow-text">
                    Creates a standalone beginner lesson using
                    the selected topic and available memory.
                </div>

            </div>
            """
        )


    with col2:

        st.html(
            """
            <div class="workflow-card">

                <div class="workflow-number">2</div>

                <div class="workflow-title">
                    Evaluate
                </div>

                <div class="workflow-text">
                    Checks six strict quality dimensions using
                    hard PASS or FAIL decisions.
                </div>

            </div>
            """
        )


    with col3:

        st.html(
            """
            <div class="workflow-card">

                <div class="workflow-number">3</div>

                <div class="workflow-title">
                    Improve
                </div>

                <div class="workflow-text">
                    Converts failed criteria into actionable
                    feedback and sends it back to the generator.
                </div>

            </div>
            """
        )


    with col4:

        st.html(
            """
            <div class="workflow-card">

                <div class="workflow-number">4</div>

                <div class="workflow-title">
                    Learn
                </div>

                <div class="workflow-text">
                    Stores repeated failure feedback so future
                    generation can improve across runs.
                </div>

            </div>
            """
        )


# ============================================================
# AFTER WORKFLOW RUN
# ============================================================

else:

    st.html(
        """
        <div class="section-heading">
            📊 Workflow Summary
        </div>

        <div class="section-description">
            Final result from the self-evaluating agentic workflow.
        </div>
        """
    )


    c1, c2, c3, c4 = st.columns(
        4,
        gap="medium",
    )


    with c1:

        st.html(
            f"""
            <div class="summary-card">

                <div class="summary-label">
                    Final Status
                </div>

                <div class="summary-value">
                    {result.final_status}
                </div>

            </div>
            """
        )


    with c2:

        st.html(
            f"""
            <div class="summary-card">

                <div class="summary-label">
                    Final Attempt
                </div>

                <div class="summary-value">
                    {result.attempt}
                </div>

            </div>
            """
        )


    with c3:

        st.html(
            f"""
            <div class="summary-card">

                <div class="summary-label">
                    Rejected Attempts
                </div>

                <div class="summary-value">
                    {len(result.rejection_log)}
                </div>

            </div>
            """
        )


    with c4:

        evaluator_status = (
            result.evaluation.overall_status
            if result.evaluation
            else "N/A"
        )

        st.html(
            f"""
            <div class="summary-card">

                <div class="summary-label">
                    Evaluator Decision
                </div>

                <div class="summary-value">
                    {evaluator_status}
                </div>

            </div>
            """
        )


    st.markdown("")


    if result.final_status == "PASSED":

        st.html(
            """
            <div class="status-pass">
                ✓ LESSON APPROVED
            </div>
            """
        )

    else:

        st.html(
            """
            <div class="status-fail">
                ✕ MAXIMUM RETRIES REACHED
            </div>
            """
        )


    st.markdown("")


    lesson_tab, evaluation_tab, rejection_tab, memory_tab = st.tabs(
        [
            "📘 Final Lesson",
            "✅ Evaluation",
            "🔁 Rejection Log",
            "🧠 Memory",
        ]
    )


    # FINAL LESSON

    with lesson_tab:

        st.markdown(
            "## 📘 Final Generated Lesson"
        )

        st.caption(
            "The lesson below is the final version produced by the workflow."
        )

        st.markdown(
            result.lesson
        )


    # EVALUATION

    with evaluation_tab:

        st.markdown(
            "## ✅ Final Evaluation Rubric"
        )

        st.caption(
            "Every criterion uses a strict hard PASS or FAIL decision."
        )

        if result.evaluation:

            for check in result.evaluation.checks:

                css_class = (
                    "evaluation-pass"
                    if check.status == "PASS"
                    else "evaluation-fail"
                )

                icon = (
                    "✓"
                    if check.status == "PASS"
                    else "✕"
                )

                st.html(
                    f"""
                    <div class="{css_class}">

                        <div class="evaluation-title">
                            {icon} {check.criterion}
                            &nbsp; | &nbsp;
                            Weight: {check.weight}
                            &nbsp; | &nbsp;
                            {check.status}
                        </div>

                        <div class="evaluation-reason">
                            {check.reason}
                        </div>

                    </div>
                    """
                )


            if result.evaluation.failed_reasons:

                st.markdown(
                    "### ❌ Failed Reasons"
                )

                for reason in result.evaluation.failed_reasons:

                    st.error(
                        reason
                    )


            if result.evaluation.improvement_instructions:

                st.markdown(
                    "### 💡 Improvement Instructions"
                )

                for instruction in (
                    result.evaluation.improvement_instructions
                ):

                    st.info(
                        instruction
                    )


    # REJECTION LOG

    with rejection_tab:

        st.markdown(
            "## 🔁 Rejection Log"
        )

        st.caption(
            "Shows what failed, why it failed, and what should change on retry."
        )


        if not result.rejection_log:

            st.success(
                "The lesson passed on the first evaluation. "
                "No rejected attempts were recorded."
            )


        else:

            for rejection in result.rejection_log:

                st.html(
                    f"""
                    <div class="rejection-header">
                        Attempt {rejection.attempt} — Rejected
                    </div>
                    """
                )


                st.markdown(
                    "#### ❌ Why it failed"
                )


                for reason in rejection.failed_reasons:

                    st.write(
                        f"• {reason}"
                    )


                st.markdown(
                    "#### 💡 What should change on retry"
                )


                for instruction in (
                    rejection.improvement_instructions
                ):

                    st.write(
                        f"• {instruction}"
                    )


                with st.expander(
                    f"View rejected lesson from Attempt {rejection.attempt}"
                ):

                    st.markdown(
                        rejection.lesson
                    )


    # MEMORY

    with memory_tab:

        st.markdown(
            "## 🧠 Persistent Learning Memory"
        )

        st.caption(
            "Feedback learned from previous runs and supplied to future generations."
        )


        if result.memory_feedback:

            for item in result.memory_feedback:

                st.html(
                    f"""
                    <div class="memory-card">
                        🧠 {item}
                    </div>
                    """
                )


        else:

            st.info(
                "No persistent feedback was available at the start of this run. "
                "Repeated failures will create reusable memory over time."
            )


# ============================================================
# FOOTER
# ============================================================

st.html(
    """
    <div class="footer">

        <strong>
            Self-Evaluating Lesson Generator
        </strong>

        <br>

        LangGraph
        &nbsp; • &nbsp;
        Groq LLM
        &nbsp; • &nbsp;
        Hard PASS/FAIL Evaluation
        &nbsp; • &nbsp;
        Persistent Feedback Memory

    </div>
    """
)