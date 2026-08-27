# ✨ Self-Evaluating Lesson Generator

An agentic Generative AI application that generates beginner-friendly lessons, evaluates its own output using strict quality criteria, automatically improves rejected lessons, and stores reusable feedback for future generations.

The project demonstrates a complete **Generate → Evaluate → Improve → Learn** workflow using **LangGraph** and **Groq LLM**.

---

## 🎯 Project Objective

Traditional AI-generated educational content may contain:

- Factual inaccuracies
- Complex language
- Unexplained technical terms
- Missing examples
- Incomplete topic coverage
- Poor teaching flow

The **Self-Evaluating Lesson Generator** addresses these problems by adding an evaluator after lesson generation.

If the generated lesson fails any required quality criterion, the evaluator provides feedback and the lesson is regenerated automatically.

---

## 👨‍🎓 Target Learner

The system is designed for a beginner learner who is:

- A 12th-grade graduate from India
- From a non-English-medium background
- Comfortable with limited English vocabulary
- Starting an AI/technology career
- Assumed to have zero prior knowledge of the selected topic

---

## 🔄 How the System Works

The application follows four main stages:

### 1. Generate

The generator creates a beginner-friendly lesson based on:

- User-selected topic
- Target learner profile
- Persistent feedback from previous runs
- Evaluator feedback during retries

### 2. Evaluate

The generated lesson is evaluated against six strict quality dimensions.

Each criterion receives a hard:

- `PASS`
- `FAIL`

### 3. Improve

If any required criterion fails:

1. The lesson is rejected.
2. Failure reasons are recorded.
3. Improvement instructions are generated.
4. Feedback is returned to the lesson generator.
5. A new lesson is generated.
6. The new lesson is evaluated again.

### 4. Learn

Failure patterns are stored in persistent memory.

This feedback can then be supplied during future lesson generations so that previously identified mistakes can be avoided.

---

## 🧭 Workflow

```text
User Topic
    ↓
Load Persistent Memory
    ↓
Generate Lesson
    ↓
Evaluate Lesson
    ↓
PASS? ─────────────── Yes ──→ Save Final Lesson
    │
    No
    ↓
Record Rejection
    ↓
Store Failure Feedback
    ↓
Regenerate Using Feedback
    ↓
Evaluate Again
```

The workflow stops when:

- The lesson passes all required evaluation checks, or
- The maximum number of retries is reached.

---

## ✅ Evaluation Rubric

The evaluator checks the generated lesson using six dimensions:

| Criterion | Weight |
|---|---:|
| Accurate & Grounded | 25 |
| Beginner-Friendly Language | 20 |
| Teaches by Example | 15 |
| Clear, No Unexplained Jargon | 15 |
| Covers the Key Points | 15 |
| Coherent Teaching Flow | 10 |

**Total Weight: 100**

A lesson must satisfy the required quality checks before it is accepted as the final lesson.

---

## 🔁 Self-Correction Mechanism

When a lesson fails evaluation, the system does not simply generate another random response.

The evaluator returns:

- Failed reasons
- Improvement instructions

These are supplied back to the generator during the next attempt.

For example:

```text
Attempt 1
Generate
   ↓
Evaluate
   ↓
FAIL
   ↓
Evaluator Feedback
   ↓
Regenerate
   ↓
Attempt 2
   ↓
Evaluate
   ↓
PASS
```

This creates an automated feedback loop between the generator and evaluator.

---

## 🧠 Persistent Feedback Memory

The project includes a persistent memory mechanism.

Repeated failure feedback is stored in:

```text
logs/memory.json
```

Examples of stored feedback can include:

- Avoid unexplained technical jargon.
- Define abbreviations when first introduced.
- Include concrete examples.
- Maintain logical teaching flow.
- Cover all important beginner-level concepts.

This memory can be supplied to future lesson generations.

---

## 🧪 Demo Evaluator Rejection

The Streamlit application contains a:

**Demo evaluator rejection**

option.

When enabled, the system intentionally creates a poor first attempt so the complete self-correction workflow can be demonstrated.

A successful demo can produce:

```text
Final Status: PASSED
Final Attempt: 2
Rejected Attempts: 1
Evaluator Decision: PASS
```

This demonstrates:

**Generation → Rejection → Feedback → Regeneration → Approval**

The demo option is intended for testing and demonstrating the retry mechanism.

---

## 🖥️ Streamlit Dashboard

The application provides an interactive Streamlit interface where the user can:

- Enter a lesson topic
- Generate a lesson
- Run automatic evaluation
- View the final workflow status
- Inspect evaluation results
- View rejected attempts
- Inspect persistent memory feedback
- Demonstrate automatic regeneration

The dashboard contains four result sections:

### 📘 Final Lesson

Displays the final approved lesson.

### ✅ Evaluation

Shows the PASS/FAIL result for each evaluation criterion along with the evaluator's reasoning.

### 🔁 Rejection Log

Shows rejected attempts, failure reasons, improvement instructions, and the rejected lesson.

### 🧠 Memory

Displays persistent feedback available to future generations.

---

## 📂 Project Structure

```text
SELF_EVALUATING_LESSON_GENERATOR/
│
├── app.py
├── config.py
├── generator.py
├── evaluator.py
├── workflow.py
├── memory.py
├── models.py
├── prompts.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── logs/
│   ├── evaluation_history.json
│   └── memory.json
│
└── outputs/
    ├── final_lesson.md
    └── rejection_log.json
```

---

## 🛠️ Technologies Used

- **Python** — Core programming language
- **Streamlit** — Interactive web dashboard
- **LangGraph** — Agentic workflow orchestration
- **LangChain Groq** — LLM integration
- **Groq LLM** — Lesson generation and evaluation
- **Pydantic** — Structured workflow and evaluation models
- **JSON** — Evaluation history, rejection logs, and persistent feedback storage

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/shanigalanikitha/SELF_EVALUATING_LESSON_GENERATOR
cd SELF_EVALUATING_LESSON_GENERATOR
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Create a `.env` file in the project root.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Do **not** upload the real `.env` file or API key to GitHub.

Use `.env.example` only as a template.

---

## ▶️ Run the Application

Start the Streamlit application using:

```bash
streamlit run app.py
```

Streamlit will provide a local address, typically:

```text
http://localhost:8501
```

Open it in your browser.

---

## 📝 Generated Files

### `outputs/final_lesson.md`

Stores the final lesson produced by the workflow.

### `outputs/rejection_log.json`

Stores rejected lesson attempts and their associated evaluator feedback.

### `logs/evaluation_history.json`

Stores evaluation results across workflow executions.

### `logs/memory.json`

Stores reusable failure feedback for future lesson generation.

---

## 🚦Rate Limit Handling

The application handles temporary LLM API rate-limit errors.

If the Groq API returns a rate-limit error, the dashboard displays a user-friendly message asking the user to wait briefly before trying again.

---

## 🌟 Key Features

- Beginner-focused lesson generation
- Structured AI evaluation
- Six-dimensional quality rubric
- Hard PASS/FAIL decisions
- Automatic retry mechanism
- Evaluator-to-generator feedback loop
- Rejection logging
- Persistent learning feedback
- Maximum retry protection
- Interactive Streamlit dashboard
- Demo mode for intentionally testing rejection and regeneration
- API rate-limit handling

---

## 🎯 Example

Topic:

```text
Introduction to RAG
```

The system generates a structured beginner lesson covering concepts such as:

- Retrieval-Augmented Generation
- Knowledge sources
- Chunking
- Embeddings
- Vector stores
- Retrieval
- Large Language Models
- Real-world examples
- Use cases
- Limitations

The evaluator then verifies whether the lesson satisfies the defined teaching-quality requirements.

---

## 🚀 Future Improvements

Possible future extensions include:

- Multiple learner profiles
- Difficulty-level selection
- Support for multiple languages
- Additional evaluation dimensions
- Lesson export to PDF
- Quiz generation
- Human feedback integration
- Database-backed persistent memory
- Evaluation analytics dashboard

---

## 📌 Conclusion

The **Self-Evaluating Lesson Generator** demonstrates how an LLM application can move beyond one-time text generation.

Instead of accepting the first generated response, the system:

**Generates → Evaluates → Identifies Problems → Improves → Re-evaluates → Learns from Feedback**

This creates a more reliable and structured approach to AI-assisted educational content generation.
