
import json
import subprocess
import sys

from config import (
    RAG_WORKER,
    WEEK2_PROJECT,
    WORKER_TIMEOUT_SECONDS,
)
from response_models import IntegrationResponse


def ask_rag(question: str) -> IntegrationResponse:
    try:
        completed = subprocess.run(
            [sys.executable, str(RAG_WORKER), str(WEEK2_PROJECT)],
            input=json.dumps({"question": question}),
            capture_output=True,
            text=True,
            timeout=WORKER_TIMEOUT_SECONDS,
            cwd=str(WEEK2_PROJECT),
        )

        if not completed.stdout.strip():
            diagnostic = completed.stderr.strip()

            return IntegrationResponse(
                route="rag",
                question_type="rag",
                answer="RAG worker returned no response.",
                error=diagnostic or (
                    f"RAG worker exited with code {completed.returncode} "
                    "without returning JSON."
                ),
            )

        data = json.loads(completed.stdout)

        data["route"] = "rag"

        response = IntegrationResponse.model_validate(data)

        if completed.returncode != 0 and not response.error:
            response.error = (
                f"RAG worker exited unexpectedly with code "
                f"{completed.returncode}. "
                f"{completed.stderr.strip()}"
            )

        return response

    except subprocess.TimeoutExpired:
        return IntegrationResponse(
            route="rag",
            question_type="rag",
            answer="Document processing timed out.",
            error=f"RAG worker exceeded {WORKER_TIMEOUT_SECONDS} seconds.",
        )

    except Exception as exc:
        return IntegrationResponse(
            route="rag",
            question_type="rag",
            answer="Unable to process the document question.",
            error=str(exc),
        )
