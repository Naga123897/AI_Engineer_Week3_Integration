# Integrated SQL + RAG Assistant

## 1. Project Overview

The **Integrated SQL + RAG Assistant** is an AI-powered application that combines two existing AI engineering projects into a single Streamlit interface.

It integrates:

- **Week 1:** AI-Powered E-Commerce Analytics using SQL, MySQL, and Groq.
- **Week 2:** Hybrid Document Search and Retrieval-Augmented Generation (RAG).

The application accepts natural-language questions, identifies their type, routes them to the appropriate existing project, and returns a common structured response.

The goal is to demonstrate how structured database querying and document-based question answering can work together in one application.

## 2. Technologies Used

- Python
- Streamlit
- MySQL
- SQLAlchemy
- ChromaDB
- Gemini Embeddings
- LlamaIndex
- BM25
- Reciprocal Rank Fusion (RRF)
- Groq API
- Pydantic
- Python Subprocess
- Pytest

## 3. Architecture

The application follows a modular architecture.

Main components:

| Component | Responsibility |
|---|---|
| Streamlit UI | Accepts user questions and displays responses |
| Router | Classifies questions using keyword-based rules |
| SQL Adapter | Communicates with the SQL worker |
| RAG Adapter | Communicates with the RAG worker |
| SQL Worker | Calls the existing Week 1 SQL functionality |
| RAG Worker | Calls the existing Week 2 RAG functionality |
| Pydantic Models | Validate common response structures |

### Architecture Flow

1. The user submits a question through Streamlit.
2. The router identifies the question category.
3. The appropriate adapter starts its worker subprocess.
4. The worker calls the existing Week 1 or Week 2 functionality.
5. The worker returns a JSON response.
6. The adapter validates the response using Pydantic.
7. Streamlit displays the result.

For additional architecture details, see:

[Architecture Documentation](docs/architecture.md)

## 4. Question Routing

The router supports five categories:

| Category | Description |
|---|---|
| SQL | Questions requiring structured database information |
| RAG | Questions requiring information from documents |
| Mixed | Questions involving both SQL and RAG |
| Ambiguous | Questions that cannot be classified confidently |
| Unsupported | Questions outside the supported functionality |

The current router uses keyword-based rules rather than an LLM classifier.

Mixed questions are identified, but both workers are not automatically executed. The application asks the user to separate the question into SQL and document-related questions.

## 5. Integration with Existing Projects

This project reuses the existing Week 1 and Week 2 implementations.

### Week 1: SQL Analytics

The integration calls the existing:

`src/llm_api.py`

Function:

`process_question(question)`

It reuses the existing SQL analytics and Groq-powered business insight functionality.

### Week 2: Document Search and RAG

The integration reuses the existing:

`rag_pipeline.py`

It uses the existing document retrieval, hybrid search, context building, answer generation, and citation functionality.

The existing ChromaDB collection and embeddings are reused. The integration does not rebuild the vector database or regenerate embeddings.

### Environment Configuration

Each worker loads the `.env` file from its respective original project.

- Week 1 environment variables are loaded from the Week 1 project.
- Week 2 environment variables are loaded from the Week 2 project.

The workers execute as separate subprocesses using the Week 3 Python interpreter. They do not use completely separate Python virtual environments.

## 6. Project Structure

```text
AI_Engineer_Week3_Integration/
|
|-- app.py
|-- config.py
|-- response_models.py
|-- router.py
|-- README.md
|-- .env.example
|-- .gitignore
|
|-- workers/
|   |-- sql_worker.py
|   |-- rag_worker.py
|
|-- src/
|   |-- adapters/
|       |-- sql_adapter.py
|       |-- rag_adapter.py
|
|-- tests/
|   |-- test_router.py
|   |-- test_integration.py
|
|-- docs/
|   |-- architecture.md
```

## 7. Setup and Execution

### Prerequisites

- Python installed on Windows.
- Existing Week 1 project.
- Existing Week 2 project.
- Required API keys and database configuration.
- Week 3 virtual environment.

### Step 1: Navigate to the project

```powershell
cd "C:\Users\Bhavani\Desktop\thirumalesh folder\AI Engineer roadmap\AI_Engineer_Week3_Integration"
```

### Step 2: Activate the virtual environment

```powershell
& "C:\Users\Bhavani\Desktop\thirumalesh folder\AI Engineer roadmap\AI_Engineer_Week3_Integration_venv\Scripts\Activate.ps1"
```

### Step 3: Configure environment variables

Ensure the original Week 1 and Week 2 projects contain their required `.env` files.

Required Week 1 variables:

- GROQ_API_KEY
- MYSQL_HOST
- MYSQL_PORT
- MYSQL_DATABASE
- MYSQL_USER
- MYSQL_PASSWORD

Required Week 2 variables:

- GOOGLE_API_KEY
- GROQ_API_KEY
- GROQ_MODEL

Refer to `.env.example` for the documented variable names.

Do not commit actual API keys, passwords, or secret values.

### Step 4: Run the application

```powershell
streamlit run app.py
```

Streamlit will start the application in your browser.

## 8. Automated Testing

The project uses Pytest for automated testing.

Run the test suite:

```powershell
python -m pytest tests -v
```

The tests cover router behavior, integration functionality, and worker-related error handling.

## 9. Error Handling

The integration includes:

- Worker exception handling.
- Structured JSON error responses.
- Invalid JSON handling.
- Subprocess timeout handling.
- Pydantic response validation.
- Worker timeout configuration of 180 seconds.

## 10. Current Limitations

- Routing is based on keywords and predefined rules.
- The router is not an LLM-based classifier.
- Mixed questions require users to separate their questions.
- Workers use the Week 3 Python interpreter rather than independent virtual environments.
- SQL and RAG functionality depend on the availability and configuration of their original projects and external services.

## 11. Security

- API keys and database passwords are stored in the original project `.env` files.
- Secret files and local environment folders are excluded through `.gitignore`.
- `.env.example` documents required variables without containing actual credentials.
- Original project databases and configuration files are not copied into the integration repository.

## 12. Current Project Status

The core SQL and RAG integration has been implemented and verified.

### Completed Verification

- SQL integration manually tested: PASS.
- RAG integration manually tested: PASS.
- Ambiguous question handling manually tested: PASS.
- Mixed question handling manually tested: PASS.
- Unsupported question handling manually tested: PASS.
- Five manual Streamlit scenarios passed.
- Automated test suite: 23/23 passed.
- SQL and RAG worker integration verified.
- Structured response validation implemented.
- Error handling and timeout handling reviewed.
- README and architecture documentation reviewed.

### Project Completion Status

- SQL and RAG integration: Complete.
- Manual Streamlit testing: 5/5 passed.
- Automated testing: 23/23 passed.
- Documentation: Verified.
- Git repository initialization: Complete.
- Local Git commit: Complete.
- GitHub publication: Complete.
- Git remote and branch tracking: Verified.
- Final Git status: Clean.
- GitHub repository verification: Complete.

**Current status:** Week 3 SQL and RAG integration is implemented, tested, documented, committed, and published to GitHub.

