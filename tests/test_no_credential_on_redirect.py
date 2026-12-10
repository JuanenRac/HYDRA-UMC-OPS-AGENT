# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_no_credential_on_redirect.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A request that carries a credential stops at a redirect: the credential never reaches the address the answer names."""
from __future__ import annotations

import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from hydra_umc_ops_agent import llm_propose

MODULES = (llm_propose,)


class RedirectTests(unittest.TestCase):
    def serve(self, handler: type[BaseHTTPRequestHandler]) -> str:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}/"

    def test_the_token_is_not_sent_on(self) -> None:
        reached: list[str | None] = []

        class Target(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                reached.append(self.headers.get("Authorization"))
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *arguments: object) -> None:
                pass

        target = self.serve(Target)

        class Redirect(Target):
            def do_GET(self) -> None:
                self.send_response(302)
                self.send_header("Location", target)
                self.send_header("Content-Length", "0")
                self.end_headers()

        first = self.serve(Redirect)
        for module in MODULES:
            with self.subTest(module=module.__name__):
                request = urllib.request.Request(first, headers={"Authorization": "Bearer a-token-that-stays-home"})
                with self.assertRaises(urllib.error.HTTPError) as refused:
                    module._open_url(request, timeout=5)
                self.assertEqual(refused.exception.code, 302)
                refused.exception.close()
        self.assertEqual(reached, [])


if __name__ == "__main__":
    unittest.main()
