"""Verify optional RAG shadow leaves actual BiologyAgent tool replies unchanged."""
import contextlib
import io
import json
import os
from unittest.mock import patch

from biology_agent import BiologyAgent
import rag_shadow


def wait_shadow():
    if not rag_shadow._BUSY.acquire(timeout=10):
        raise RuntimeError("Shadow worker did not finish")
    rag_shadow._BUSY.release()


def main():
    agent = BiologyAgent()
    call = {"id": "rag-shadow-test", "name": "retrieve_knowledge",
            "args": {"query": "Fotosentez nasıl gerçekleşir?"}}
    with patch.dict(os.environ, {"GULDIA_RAG_SHADOW": "0"}):
        with patch.object(rag_shadow, "submit_shadow",
                          side_effect=AssertionError("Disabled shadow invoked")) as submit:
            baseline = agent.execute(call)
            assert not submit.called
    assert baseline["status"] == "ok"
    print("DISABLED FLAG: PASS")

    output = io.StringIO()
    with patch.dict(os.environ, {"GULDIA_RAG_SHADOW": "1"}):
        with contextlib.redirect_stdout(output):
            actual = agent.execute(call)
            wait_shadow()
    assert actual == baseline, "Legacy reply changed"
    events = [json.loads(line.removeprefix("[RAG SHADOW] "))
              for line in output.getvalue().splitlines()
              if line.startswith("[RAG SHADOW] ")]
    assert len(events) == 1
    event = events[0]
    assert event["status"] == "ok" and len(event["candidates"]) == 5
    assert event["evidence_verified"] is False
    assert all(set(c) == {"id", "source", "page", "score"}
               for c in event["candidates"])
    print("LOCAL SHADOW:", json.dumps(event, ensure_ascii=False))
    print("LEGACY RESPONSE UNCHANGED: PASS")

    output = io.StringIO()
    with patch.dict(os.environ, {"GULDIA_RAG_SHADOW": "1"}):
        with patch.object(rag_shadow, "retrieve_shadow",
                          side_effect=TimeoutError("simulated failure")):
            with contextlib.redirect_stdout(output):
                failed = agent.execute(call)
                wait_shadow()
    assert failed == baseline
    assert "[RAG SHADOW ERROR] TimeoutError" in output.getvalue()
    print("SHADOW FAILURE ISOLATION: PASS")
    print("BIOLOGY RAG SHADOW INTEGRATION: PASS")


if __name__ == "__main__":
    main()
