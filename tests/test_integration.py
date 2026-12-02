
import json
import subprocess
from unittest.mock import Mock, patch

from response_models import IntegrationResponse
from src.adapters.sql_adapter import ask_sql
from src.adapters.rag_adapter import ask_rag


# -------------------------
# Successful SQL response
# -------------------------

def test_sql_adapter_returns_structured_response():
    expected = IntegrationResponse(
        route="sql",
        question_type="total_orders",
        answer="There are 100 orders.",
    )

    with patch("src.adapters.sql_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=0,
            stdout=expected.model_dump_json(),
            stderr="",
        )

        response = ask_sql("What is the total number of orders?")

        assert response.route == "sql"
        assert response.question_type == "total_orders"
        assert response.answer == "There are 100 orders."
        assert response.error is None


# -------------------------
# Successful RAG response
# -------------------------

def test_rag_adapter_returns_structured_response():
    expected = IntegrationResponse(
        route="rag",
        question_type="rag",
        answer="The document explains security.",
        sources=[],
    )

    with patch("src.adapters.rag_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=0,
            stdout=expected.model_dump_json(),
            stderr="",
        )

        response = ask_rag(
            "What does the document say about security?"
        )

        assert response.route == "rag"
        assert response.answer == "The document explains security."
        assert response.error is None


# -------------------------
# SQL structured worker error
# -------------------------

def test_sql_adapter_preserves_structured_worker_error():
    worker_response = {
        "question_type": "unknown",
        "answer": "SQL processing failed.",
        "error": "Database connection failed.",
    }

    with patch("src.adapters.sql_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=1,
            stdout=json.dumps(worker_response),
            stderr="",
        )

        response = ask_sql("How many orders are there?")

        assert response.route == "sql"
        assert response.question_type == "unknown"
        assert response.answer == "SQL processing failed."
        assert response.error == "Database connection failed."


# -------------------------
# RAG structured worker error
# -------------------------

def test_rag_adapter_preserves_structured_worker_error():
    worker_response = {
        "question_type": "rag",
        "answer": "Document question processing failed.",
        "error": "ChromaDB connection failed.",
    }

    with patch("src.adapters.rag_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=1,
            stdout=json.dumps(worker_response),
            stderr="",
        )

        response = ask_rag("Explain the document.")

        assert response.route == "rag"
        assert response.answer == "Document question processing failed."
        assert response.error == "ChromaDB connection failed."


# -------------------------
# SQL timeout
# -------------------------

def test_sql_adapter_handles_timeout():
    with patch(
        "src.adapters.sql_adapter.subprocess.run",
        side_effect=subprocess.TimeoutExpired(
            cmd="sql_worker",
            timeout=180,
        ),
    ):
        response = ask_sql("How many orders are there?")

        assert response.route == "sql"
        assert response.question_type == "unknown"
        assert response.answer == "SQL processing timed out."
        assert "180 seconds" in response.error


# -------------------------
# RAG timeout
# -------------------------

def test_rag_adapter_handles_timeout():
    with patch(
        "src.adapters.rag_adapter.subprocess.run",
        side_effect=subprocess.TimeoutExpired(
            cmd="rag_worker",
            timeout=180,
        ),
    ):
        response = ask_rag("Explain the document.")

        assert response.route == "rag"
        assert response.answer == "Document processing timed out."
        assert "180 seconds" in response.error


# -------------------------
# Invalid SQL worker JSON
# -------------------------

def test_sql_adapter_handles_invalid_worker_json():
    with patch("src.adapters.sql_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=0,
            stdout="Invalid JSON",
            stderr="",
        )

        response = ask_sql("How many orders are there?")

        assert response.route == "sql"
        assert response.answer == "Unable to process the SQL question."
        assert response.error is not None


# -------------------------
# Invalid RAG worker JSON
# -------------------------

def test_rag_adapter_handles_invalid_worker_json():
    with patch("src.adapters.rag_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=0,
            stdout="Invalid JSON",
            stderr="",
        )

        response = ask_rag("Explain the document.")

        assert response.route == "rag"
        assert response.answer == "Unable to process the document question."
        assert response.error is not None


# -------------------------
# Common response model
# -------------------------

def test_integration_response_default_values():
    response = IntegrationResponse(
        route="rag",
        question_type="rag",
        answer="Test answer.",
    )

    assert response.sources == []
    assert response.result_data is None
    assert response.usage_data is None
    assert response.error is None


# -------------------------
# Empty worker output
# -------------------------

def test_sql_adapter_handles_empty_worker_output():
    with patch("src.adapters.sql_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=1,
            stdout="",
            stderr="SQL worker crashed.",
        )

        response = ask_sql("How many orders are there?")

        assert response.answer == "SQL worker returned no response."
        assert response.error == "SQL worker crashed."


def test_rag_adapter_handles_empty_worker_output():
    with patch("src.adapters.rag_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=1,
            stdout="",
            stderr="RAG worker crashed.",
        )

        response = ask_rag("Explain the document.")

        assert response.answer == "RAG worker returned no response."
        assert response.error == "RAG worker crashed."


# -------------------------
# Unexpected worker exit code
# -------------------------

def test_sql_adapter_handles_unexpected_return_code():
    worker_response = {
        "question_type": "total_orders",
        "answer": "There are 100 orders.",
    }

    with patch("src.adapters.sql_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=2,
            stdout=json.dumps(worker_response),
            stderr="Unexpected SQL worker exit.",
        )

        response = ask_sql("How many orders are there?")

        assert response.answer == "There are 100 orders."
        assert "exited unexpectedly with code 2" in response.error


def test_rag_adapter_handles_unexpected_return_code():
    worker_response = {
        "question_type": "rag",
        "answer": "The document explains security.",
    }

    with patch("src.adapters.rag_adapter.subprocess.run") as mock_run:
        mock_run.return_value = Mock(
            returncode=2,
            stdout=json.dumps(worker_response),
            stderr="Unexpected RAG worker exit.",
        )

        response = ask_rag("Explain the document.")

        assert response.answer == "The document explains security."
        assert "exited unexpectedly with code 2" in response.error

