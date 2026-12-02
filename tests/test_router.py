
from unittest.mock import patch

from router import classify_question, route_question
from response_models import IntegrationResponse


def test_sql_classification():
    assert classify_question(
        "What is the total number of orders?"
    ) == "sql"


def test_rag_classification():
    assert classify_question(
        "What does the document say about security?"
    ) == "rag"


def test_mixed_classification():
    assert classify_question(
        "Compare the document sales figures against the database"
    ) == "mixed"


def test_ambiguous_classification():
    assert classify_question(
        "Explain artificial intelligence"
    ) == "ambiguous"


def test_empty_question():
    assert classify_question("") == "unsupported"

def test_unsupported_classification():
    assert classify_question(
        "What is the capital of Japan?"
    ) == "unsupported"


def test_unsupported_question_does_not_call_adapters():
    with patch("router.ask_sql") as sql, \
         patch("router.ask_rag") as rag:

        response = route_question(
            "What is the capital of Japan?"
        )

        assert response.route == "unsupported"
        sql.assert_not_called()
        rag.assert_not_called()


@patch("router.ask_sql")
def test_sql_routing(mock_sql):
    expected = IntegrationResponse(
        route="sql",
        question_type="total_orders",
        answer="There are 100 orders.",
    )

    mock_sql.return_value = expected

    response = route_question(
        "What is the total number of orders?"
    )

    assert response.route == "sql"
    mock_sql.assert_called_once()


@patch("router.ask_rag")
def test_rag_routing(mock_rag):
    expected = IntegrationResponse(
        route="rag",
        question_type="rag",
        answer="The document explains security.",
    )

    mock_rag.return_value = expected

    response = route_question(
        "What does the document say about security?"
    )

    assert response.route == "rag"
    mock_rag.assert_called_once()


def test_mixed_question_does_not_call_adapters():
    with patch("router.ask_sql") as sql, \
         patch("router.ask_rag") as rag:

        response = route_question(
            "Compare the document sales figures against the database"
        )

        assert response.route == "mixed"
        sql.assert_not_called()
        rag.assert_not_called()
