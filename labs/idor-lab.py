#!/usr/bin/env python3
"""Minimal stdlib IDOR lab for dogfooding boombug. Authorized practice only."""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

USERS = {
    "alice": {"id": 1, "password": "alice", "role": "user"},
    "bob": {"id": 2, "password": "bob", "role": "user"},
    "admin": {"id": 3, "password": "admin", "role": "admin"},
}
ORDERS = {
    101: {"owner": 1, "item": "laptop", "total": 1200, "email": "alice@lab.test"},
    102: {"owner": 1, "item": "mouse", "total": 25, "email": "alice@lab.test"},
    201: {"owner": 2, "item": "phone", "total": 800, "email": "bob@lab.test", "ssn_last4": "4432"},
    301: {"owner": 3, "item": "server", "total": 9000, "email": "admin@lab.test"},
}
SESSIONS: dict[str, int] = {}


class Handler(BaseHTTPRequestHandler):
    server_version = "AmbarIdorLab/1.0"

    def log_message(self, fmt, *args):
        print(f"[lab] {self.address_string()} {fmt % args}")

    def _json(self, code: int, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _uid(self):
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            return SESSIONS.get(auth[7:].strip())
        return None

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/health":
            return self._json(200, {"ok": True})
        if u.path == "/api/me":
            uid = self._uid()
            if not uid:
                return self._json(401, {"error": "auth required"})
            user = next(x for x in USERS.values() if x["id"] == uid)
            return self._json(200, {"id": user["id"], "role": user["role"]})
        if u.path.startswith("/api/orders/"):
            # Intentional IDOR: auth checked, ownership NOT checked
            uid = self._uid()
            if not uid:
                return self._json(401, {"error": "auth required"})
            try:
                oid = int(u.path.rsplit("/", 1)[-1])
            except ValueError:
                return self._json(400, {"error": "bad id"})
            order = ORDERS.get(oid)
            if not order:
                return self._json(404, {"error": "missing"})
            return self._json(200, {"id": oid, **order})
        if u.path == "/api/orders":
            uid = self._uid()
            if not uid:
                return self._json(401, {"error": "auth required"})
            mine = [{"id": i, **o} for i, o in ORDERS.items() if o["owner"] == uid]
            return self._json(200, {"orders": mine})
        return self._json(404, {"error": "not found"})

    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode() or "{}")
        except json.JSONDecodeError:
            data = {}
        if u.path == "/api/login":
            user = USERS.get(str(data.get("username", "")))
            if not user or user["password"] != data.get("password"):
                return self._json(401, {"error": "invalid"})
            token = f"tok-{user['id']}-{user['role']}"
            SESSIONS[token] = user["id"]
            return self._json(200, {"token": token, "user_id": user["id"]})
        return self._json(404, {"error": "not found"})


def main():
    host, port = "127.0.0.1", 8765
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"IDOR lab on http://{host}:{port}")
    print("accounts: alice/alice  bob/bob  admin/admin")
    print("try: GET /api/orders/201 as alice (should be Bob's order — IDOR)")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
