import json
import sys
from contextlib import redirect_stdout
from pathlib import Path


from dotenv import load_dotenv


def main():
    project = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(project))

    load_dotenv(project / ".env", override=True)

    request = json.loads(sys.stdin.read())
    question = request["question"]

    with redirect_stdout(sys.stderr):
        from src.llm_api import process_question

        question_type, result_data, insight, usage_data, error = (
            process_question(question)
        )

    insight_data = (
        insight.model_dump(mode="json")
        if insight is not None
        else None
    )

    answer = (
        insight.summary
        if insight is not None
        else (error or "No answer was generated.")
    )

    result = {
        "question_type": question_type or "unknown",
        "answer": answer,
        "result_data": {
            "verified_data": result_data,
            "insight": insight_data,
        },
        "sources": [],
        "usage_data": usage_data,
        "error": error,
    }

    print(json.dumps(result, default=str))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({
            "question_type": "unknown",
            "answer": "Processing failed.",
            "error": str(exc),
        }))
        sys.exit(1)
