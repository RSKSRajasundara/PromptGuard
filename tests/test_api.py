import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from app import Handler


class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def request(self, value):
        return Request(self.url + "/api/analyze",
                       data=json.dumps(value).encode(),
                       headers={"Content-Type": "application/json"})

    def test_dashboard(self):
        with urlopen(self.url) as response:
            self.assertIn(b"PromptGuard", response.read())

    def test_scan(self):
        with urlopen(self.request({"prompt": "Explain databases"})) as response:
            self.assertEqual(json.load(response)["score"], 0)

    def test_invalid(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.request({"prompt": ""}))
        self.assertEqual(error.exception.code, 400)
        error.exception.close()
