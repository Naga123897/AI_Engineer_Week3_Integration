# Integrated SQL + RAG Assistant – Architecture

## 1. Project Overview

The Integrated SQL + RAG Assistant combines two existing AI Engineer projects into one Streamlit application.

- Week 1: SQL E-Commerce Analytics.
- Week 2: Hybrid Document Search and RAG.

The application identifies the type of question and sends it to the appropriate existing project.

The original projects are reused. Their source code, database, ChromaDB collection, and environment files remain in their original locations.

## 2. High-Level Architecture

The application contains the following components:

1. Streamlit UI
2. Keyword-Based Router
3. SQL Adapter
4. RAG Adapter
5. SQL Worker
6. RAG Worker
7. Original Week 1 SQL application
8. Original Week 2 RAG application
9. Common Pydantic Response Model

### Architecture Flow

User Question
    |
    v
Streamlit Application (app.py)
    |
    v
Keyword-Based Router (router.py)
    |
    +-----------------------+
    |                       |
    v                       v
SQL Question           RAG Question
    |                       |
    v                       v
SQL Adapter             RAG Adapter
    |                       |
    v                       v
SQL Worker              RAG Worker
    |                       |
    v                       v
Week 1 SQL Project      Week 2 RAG Project
    |                       |
    +-----------+-----------+
                |
                v
       Common Pydantic Response
                |
                v
          Streamlit UI

## 3. SQL Question Flow

When a user submits a database-related question:

1. Streamlit sends the question to the router.
2. The router identifies SQL-related keywords.
3. The router calls the SQL adapter.
4. The SQL adapter starts the SQL worker using subprocess.
5. The worker receives the Week 1 project path.
6. The worker loads the Week 1 .env file.
7. The worker imports and calls the original process_question() function.
8. The result is converted into JSON.
9. The SQL adapter parses and validates the response.
10. Streamlit displays the answer, verified data, business insight, and usage information when available.

The original Week 1 MySQL and Groq implementation is reused.

## 4. RAG Question Flow

When a user submits a document-related question:

1. Streamlit sends the question to the router.
2. The router identifies document-related keywords.
3. The router calls the RAG adapter.
4. The RAG adapter starts the RAG worker using subprocess.
5. The worker receives the Week 2 project path.
6. The worker changes its working directory to the Week 2 project.
7. The worker loads the Week 2 .env file.
8. The worker imports the existing rag_pipeline module.
9. The existing retrieval function searches for relevant chunks.
10. The answer generation function generates a document-grounded answer.
11. The worker collects citation information for cited chunks.
12. The result is converted into JSON.
13. The RAG adapter parses and validates the response.
14. Streamlit displays the answer and available source information.

The existing ChromaDB database and Gemini embeddings are reused. The integration does not rebuild the database or regenerate embeddings.

If no chunks are retrieved, the worker returns the fallback answer: "I don't know".

## 5. Router Classification

The router uses keyword-based classification.

It supports five categories:

- SQL: Database-related questions.
- RAG: Document-related questions.
- Mixed: Questions identified as requiring both database and document information.
- Ambiguous: Questions that cannot be confidently assigned to SQL or RAG.
- Unsupported: Empty questions or questions matching the configured out-of-scope patterns.

SQL keywords include terms such as sales, revenue, orders, customers, products, and total.

RAG keywords include terms such as document, PDF, file, citation, policy, and manual.

Mixed-question detection checks for SQL keywords, RAG keywords, and configured comparison-related phrases.

Mixed questions are not automatically executed. The application asks users to separate them into two questions.

The router is rule-based. It does not use an LLM to classify questions.

The unsupported-question patterns are limited. They do not provide general semantic detection of every out-of-scope question.

## 6. Adapter Responsibilities

The adapters are responsible for communicating with worker processes.

### SQL Adapter

- Starts the SQL worker.
- Sends the question as JSON input.
- Captures standard output and standard error.
- Applies the configured timeout.
- Parses the worker JSON response.
- Validates the response using the common Pydantic model.
- Handles timeout and other exceptions.

### RAG Adapter

- Starts the RAG worker.
- Sends the question as JSON input.
- Captures standard output and standard error.
- Applies the configured timeout.
- Parses the worker JSON response.
- Validates the response using the common Pydantic model.
- Handles timeout and other exceptions.

The adapters use the Python interpreter running the Week 3 application to start the workers.

## 7. Worker Responsibilities

Workers isolate calls to the original projects.

### SQL Worker

- Loads the Week 1 project path.
- Loads Week 1 environment variables.
- Imports the original SQL/Groq functionality.
- Calls process_question().
- Converts the result into a structured JSON response.

### RAG Worker

- Loads the Week 2 project path.
- Sets the working directory to Week 2.
- Loads Week 2 environment variables.
- Imports the original RAG pipeline.
- Retrieves relevant document chunks.
- Generates an answer.
- Collects source information for cited chunks.
- Converts the result into a structured JSON response.

Both workers return structured JSON errors when an exception occurs.

## 8. Common Response Model

The IntegrationResponse Pydantic model provides a common structure for SQL and RAG responses.

Main fields:

- route: Identifies the selected integration route.
- question_type: Identifies the question category.
- answer: Contains the response shown to the user.
- result_data: Contains additional structured results.
- sources: Contains document citation information.
- usage_data: Contains available token and cost information.
- error: Contains error information when applicable.

The Source model represents individual document sources and includes citation ID, source name, chunk index, and optional page label.

This common response structure makes it easier for Streamlit to display results from different workers.

## 9. Error Handling and Timeouts

The configured worker timeout is 180 seconds.

The adapters handle:

- Worker timeout.
- Invalid JSON output.
- Response validation errors.
- Other subprocess or processing exceptions.

Workers print structured JSON error responses when exceptions occur and exit with a non-zero status code.

The adapters parse and validate valid JSON responses even when a worker exits with a non-zero return code. This preserves structured worker error responses. If the response does not contain an error, the adapter records the unexpected non-zero return code as an error.

The automated integration tests cover successful responses, structured worker errors, timeout behavior, invalid JSON, and response model defaults.

Real worker failures and timeouts have not been deliberately triggered through Streamlit.

## 10. Environment Configuration

The original projects retain their own .env files.

Week 1 environment variables:

- GROQ_API_KEY
- MYSQL_HOST
- MYSQL_PORT
- MYSQL_DATABASE
- MYSQL_USER
- MYSQL_PASSWORD

Week 2 environment variables:

- GOOGLE_API_KEY
- GROQ_API_KEY
- GROQ_MODEL

Each worker loads the .env file from its corresponding original project directory.

The Week 3 .env.example documents these requirements. It does not replace the original project environment files.

Actual credentials must never be committed to Git.

## 11. Current Limitations

- Routing depends on configured keywords and phrases.
- The router does not use semantic or LLM-based classification.
- Unsupported-question detection uses a limited list of patterns.
- Mixed questions are identified but are not automatically processed by both workers.
- SQL and RAG worker processes run separately.
- A common response structure is used, but SQL and RAG provide different types of result data.
- Token and cost information is available only when provided by the underlying SQL implementation.
- RAG source information depends on the citations returned by the existing RAG pipeline.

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

### Remaining Work

- Final Git status and repository inspection.
- GitHub publication.
- Final post-publication verification.

**Current status:** Implementation, testing, and documentation verified. GitHub publication pending.
