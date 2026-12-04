import base64
from http.client import HTTPConnection
from threading import Thread
import unittest
from urllib.parse import urlencode

from starter.app import HOME, LabServer


class PracticeAppsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = LabServer(("127.0.0.1", 0))
        cls.worker = Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def get(self, path, user=None, headers=None):
        headers = dict(headers or {})
        if user:
            login = f"{user}:{self.server.passwords[user]}".encode()
            headers["Authorization"] = "Basic " + base64.b64encode(login).decode()
        conn = HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)
        try:
            conn.request("GET", path, headers=headers)
            response = conn.getresponse()
            return response.status, response.read().decode(), dict(response.getheaders())
        finally:
            conn.close()

    def test_home_links_all_six_apps(self):
        status, body, _ = self.get("/")
        self.assertEqual(status, 200)
        for path in HOME:
            self.assertIn(f"href='{path}'", body)

    def test_supply_returns_matching_names_only(self):
        status, body, _ = self.get("/supply?q=notebook")
        self.assertEqual(status, 200)
        self.assertIn("<li>Notebook</li>", body)
        self.assertNotIn("<li>Pencil</li>", body)
        self.assertNotIn("<li>Notebook</li>", self.get("/supply?q=unlisted")[1])

    def test_only_registered_public_documents_are_served(self):
        status, body, headers = self.get("/documents/welcome")
        self.assertEqual(status, 200)
        self.assertIn("Welcome", body)
        self.assertTrue(headers["Content-Type"].startswith("text/plain"))
        self.assertEqual(self.get("/documents/unlisted")[0], 404)

    def test_invoice_visible_to_owner_only(self):
        path = "/invoices/a4b6cc87-3ecd-4442-b28b-ada3adcf183c"
        self.assertEqual(self.get(path)[0], 401)
        status, body, _ = self.get(path, "alex")
        self.assertEqual(status, 200)
        self.assertIn("Practice invoice: notebooks", body)
        self.assertEqual(self.get(path, "sam")[0], 404)
        self.assertNotIn("Practice invoice: notebooks", self.get("/invoices", "sam")[1])

    def test_staff_portal_requires_staff_role(self):
        self.assertEqual(self.get("/staff")[0], 401)
        self.assertEqual(self.get("/staff", "alex")[0], 403)
        self.assertEqual(self.get("/staff", "sam")[0], 200)

    def test_maintenance_status_is_public_but_archives_are_not(self):
        self.assertIn("Public maintenance status: normal", self.get("/backups")[1])
        self.assertEqual(self.get("/backups/archive")[0], 404)

    def test_feedback_is_rendered_as_literal_text(self):
        message = "Planning notes: R&D < draft"
        status, body, headers = self.get("/feedback?" + urlencode({"message": message}))
        self.assertEqual(status, 200)
        self.assertIn("R&amp;D &lt; draft", body)
        self.assertNotIn(message, body)
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])

    def test_unknown_host_is_rejected(self):
        self.assertEqual(self.get("/", headers={"Host": "external.invalid"})[0], 400)

    def test_ambiguous_query_is_rejected(self):
        self.assertEqual(self.get("/supply?q=Pencil&q=Notebook")[0], 400)


if __name__ == "__main__":
    unittest.main()
