from __future__ import annotations

import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import server


class AIServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads((Path(__file__).resolve().parents[1] / "dashboard/data.json").read_text(encoding="utf-8"))

    def test_local_answer_gmv(self) -> None:
        answer = server.local_answer("GMV 是多少？", self.data)
        self.assertIn("GMV", answer)
        self.assertIn("unit_price", answer)

    def test_local_answer_refund(self) -> None:
        answer = server.local_answer("退款率怎么样？", self.data)
        self.assertIn("退款率", answer)

    def test_model_requires_key(self) -> None:
        with patch.object(server, "AI_API_KEY", ""):
            with self.assertRaises(RuntimeError):
                server.call_model("GMV", [], server.build_context(self.data))

    def test_placeholder_endpoint(self) -> None:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.AIRequestHandler)
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            body = json.dumps({"question": "GMV 是多少？", "history": []}).encode("utf-8")
            request = urllib.request.Request(
                f"http://127.0.0.1:{httpd.server_port}/api/ai/chat",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with patch.object(server, "AI_API_KEY", ""):
                with urllib.request.urlopen(request, timeout=5) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual("placeholder", payload["source"])
            self.assertEqual("generated-demo", payload["data_mode"])
        finally:
            httpd.shutdown()
            httpd.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
