import json
import os
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

from dotenv import load_dotenv


def main():
    project = Path(sys.argv[1]).resolve()
    os.chdir(project)
    sys.path.insert(0, str(project))

    load_dotenv(project / ".env", override=True)

    request = json.loads(sys.stdin.read())
    question = request["question"]

    with redirect_stdout(sys.stderr):
        import rag_pipeline

        retrieved_chunks = rag_pipeline.retrieve_chunks(question)

        if not retrieved_chunks:
            answer = "I don't know"
        else:
            answer = rag_pipeline.generate_answer(
                question,
                retrieved_chunks
            )

    cited_ids = set(re.findall(r"\[S\d+\]", answer))

    sources = []
    if answer != "I don't know":
        for chunk in retrieved_chunks:
            citation = f"[{chunk.get('citation_id')}]"

            if citation in cited_ids:
                sources.append({
                    "citation_id": citation,
                    "source": chunk.get("source", "unknown"),
                    "chunk_index": chunk.get("chunk_index", "unknown"),
                    "page_label": chunk.get("page_label"),
                })

    result = {
        "question_type": "rag",
        "answer": answer,
        "result_data": None,
        "sources": sources,
        "usage_data": None,
        "error": None,
    }

    print(json.dumps(result, default=str))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({
            "question_type": "rag",
            "answer": "Document question processing failed.",
            "error": str(exc),
        }))
        sys.exit(1)
