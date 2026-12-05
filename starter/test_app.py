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

    def get(self, path, headers=None):
        headers = dict(headers or {})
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

    def test_all_six_apps_open_without_a_password(self):
        for path in HOME:
            with self.subTest(path=path):
                status, _, headers = self.get(path)
                self.assertEqual(status, 200)
                self.assertNotIn("WWW-Authenticate", headers)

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

    def test_demo_invoice_visible_to_owner_view_only(self):
        path = "/invoices/a4b6cc87-3ecd-4442-b28b-ada3adcf183c"
        status, body, _ = self.get(path)
        self.assertEqual(status, 200)
        self.assertIn("Practice invoice: notebooks", body)
        self.assertEqual(self.get(f"{path}?as=sam")[0], 404)
        sam_invoice = "/invoices/d44f08b9-0850-4662-8f88-ae666752d5b7?as=sam"
        sam_list = self.get("/invoices?as=sam")[1]
        self.assertIn(f"href='{sam_invoice}'", sam_list)
        self.assertNotIn("Practice invoice: notebooks", sam_list)
        self.assertEqual(self.get(sam_invoice)[0], 200)

    def test_demo_staff_portal_shows_staff_view_only(self):
        status, body, _ = self.get("/staff?as=alex")
        self.assertEqual(status, 403)
        self.assertIn("href='/staff?as=sam'", body)
        self.assertEqual(self.get("/staff?as=sam")[0], 200)

    def test_unknown_demo_view_is_rejected(self):
        self.assertEqual(self.get("/staff?as=unknown")[0], 400)

    def test_practice_server_rejects_non_loopback_bind(self):
        with self.assertRaises(ValueError):
            LabServer(("0.0.0.0", 0))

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
