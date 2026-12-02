
import json
import subprocess
import sys

from config import (
    SQL_WORKER,
    WEEK1_PROJECT,
    WORKER_TIMEOUT_SECONDS,
)
from response_models import IntegrationResponse


def ask_sql(question: str) -> IntegrationResponse:
    try:
        completed = subprocess.run(
            [sys.executable, str(SQL_WORKER), str(WEEK1_PROJECT)],
            input=json.dumps({"question": question}),
            capture_output=True,
            text=True,
            timeout=WORKER_TIMEOUT_SECONDS,
            cwd=str(WEEK1_PROJECT),
        )

        if not completed.stdout.strip():
            diagnostic = completed.stderr.strip()

            return IntegrationResponse(
                route="sql",
                question_type="unknown",
                answer="SQL worker returned no response.",
                error=diagnostic or (
                    f"SQL worker exited with code {completed.returncode} "
                    "without returning JSON."
                ),
            )

        data = json.loads(completed.stdout)

        data["route"] = "sql"

        response = IntegrationResponse.model_validate(data)

        if completed.returncode != 0 and not response.error:
            response.error = (
                f"SQL worker exited unexpectedly with code "
                f"{completed.returncode}. "
                f"{completed.stderr.strip()}"
            )

        return response

    except subprocess.TimeoutExpired:
        return IntegrationResponse(
            route="sql",
            question_type="unknown",
            answer="SQL processing timed out.",
            error=f"SQL worker exceeded {WORKER_TIMEOUT_SECONDS} seconds.",
        )

    except Exception as exc:
        return IntegrationResponse(
            route="sql",
            question_type="unknown",
            answer="Unable to process the SQL question.",
            error=str(exc),
        )
