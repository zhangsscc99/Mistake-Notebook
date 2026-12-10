"""Local HTTP server. Bind address stays on localhost."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict
from urllib.parse import urlparse

from src.http_api.contracts import HttpSettings


def load_http_settings() -> HttpSettings:
    return HttpSettings(
        host=os.environ.get("RAG_HTTP_HOST", "127.0.0.1"),
        port=int(os.environ.get("RAG_HTTP_PORT", "8091")),
        token=os.environ.get("RAG_HTTP_TOKEN", "local-dev"),
    )


def make_handler(service: Any, token: str) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if path == "/health":
                self._send(200, service.health())
                return
            self._send(404, {"error": "not found"})

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if not self._authorized():
                self._send(401, {"error": "unauthorized"})
                return
            try:
                payload = self._read_json()
            except ValueError as exc:
                self._send(400, {"error": str(exc)})
                return
            try:
                if path == "/v1/query":
                    result = service.query(
                        query=str(payload.get("query") or ""),
                        user_id=str(payload.get("user_id") or ""),
                        top_k=int(payload.get("top_k") or 3),
                        mode=str(payload.get("mode") or "rerank"),
                    )
                elif path == "/v1/compare":
                    result = service.compare(
                        query=str(payload.get("query") or ""),
                        user_id=str(payload.get("user_id") or ""),
                        top_k=int(payload.get("top_k") or 10),
                    )
                elif path == "/v1/documents" and self.command == "DELETE":
                    result = service.delete_mistake(
                        user_id=str(payload.get("user_id") or ""),
                        question_id=str(payload.get("question_id") or ""),
                    )
                elif path == "/v1/documents":
                    tags = payload.get("tags") or []
                    if isinstance(tags, str):
                        tags = [part for part in tags.split(",") if part]
                    result = service.upsert_mistake(
                        user_id=str(payload.get("user_id") or ""),
                        question_id=str(payload.get("question_id") or ""),
                        content=str(payload.get("content") or ""),
                        answer=str(payload.get("answer") or ""),
                        analysis=str(payload.get("analysis") or ""),
                        tags=list(tags),
                        category=str(payload.get("category") or ""),
                        image_url=str(payload.get("image_url") or ""),
                    )
                else:
                    self._send(404, {"error": "not found"})
                    return
            except ValueError as exc:
                self._send(400, {"error": str(exc)})
                return
            except Exception as exc:  # retrieval or embedding failure
                self._send(503, {"error": str(exc)})
                return
            self._send(200, result)

        def do_DELETE(self) -> None:  # noqa: N802
            self.do_POST()

        def _authorized(self) -> bool:
            header = self.headers.get("Authorization", "")
            supplied = header[7:].strip() if header.startswith("Bearer ") else self.headers.get("X-RAG-Token", "")
            return supplied == token

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length") or "0")
            if length <= 0 or length > 1_000_000:
                raise ValueError("请求体无效")
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError as exc:
                raise ValueError("请求体不是 JSON") from exc
            if not isinstance(data, dict):
                raise ValueError("请求体必须是对象")
            return data

        def _send(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


def serve(service: Any, settings: HttpSettings) -> None:
    handler = make_handler(service, settings.token)
    server = ThreadingHTTPServer((settings.host, settings.port), handler)
    print(f"RAG HTTP listening on http://{settings.host}:{settings.port}", flush=True)
    server.serve_forever()


def main() -> None:
    from src.http_api.service import KnowledgeHttpService

    serve(KnowledgeHttpService.from_env(), load_http_settings())


if __name__ == "__main__":
    main()
