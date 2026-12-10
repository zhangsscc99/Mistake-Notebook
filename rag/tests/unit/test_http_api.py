"""HTTP routes without a real embedding provider."""

from __future__ import annotations

import json
import threading
from http.client import HTTPConnection

from src.http_api.contracts import collection_for
from src.http_api.server import make_handler
from http.server import ThreadingHTTPServer


class FakeKnowledge:
    def health(self):
        return {"status": "ok", "embedding_ready": False, "embedding_model": "fake"}

    def query(self, query, user_id, top_k=3):
        return {
            "collection": collection_for(user_id),
            "citations": [{
                "index": 1,
                "chunk_id": "c1",
                "question_id": "9",
                "title": "勾股定理",
                "text": "题干：直角边 3 和 4",
                "snippet": "直角边 3 和 4",
                "score": 0.8,
            }],
        }

    def upsert_mistake(self, user_id, question_id, content, answer="", analysis="", tags=None, category=""):
        return {"collection": collection_for(user_id), "chunk_id": "c1", "question_id": question_id}


def _start(service, token="local-dev"):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(service, token))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_collection_name_uses_user_id():
    assert collection_for("12") == "mistakes-12"


def test_query_requires_token_and_returns_citations():
    server = _start(FakeKnowledge())
    port = server.server_address[1]
    try:
        denied = HTTPConnection("127.0.0.1", port, timeout=2)
        denied.request("POST", "/v1/query", body=b"{}", headers={"Content-Length": "2"})
        assert denied.getresponse().status == 401

        body = json.dumps({"query": "勾股", "user_id": "12", "top_k": 3}).encode()
        client = HTTPConnection("127.0.0.1", port, timeout=2)
        client.request("POST", "/v1/query", body=body, headers={
            "Content-Type": "application/json",
            "Content-Length": str(len(body)),
            "Authorization": "Bearer local-dev",
        })
        response = client.getresponse()
        payload = json.loads(response.read().decode())
        assert response.status == 200
        assert payload["collection"] == "mistakes-12"
        assert payload["citations"][0]["title"] == "勾股定理"
    finally:
        server.shutdown()


def test_health_is_open():
    server = _start(FakeKnowledge())
    port = server.server_address[1]
    try:
        client = HTTPConnection("127.0.0.1", port, timeout=2)
        client.request("GET", "/health")
        response = client.getresponse()
        assert response.status == 200
        assert json.loads(response.read().decode())["status"] == "ok"
    finally:
        server.shutdown()
