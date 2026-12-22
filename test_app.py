import unittest
from app import app


class BasicTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_login_page(self):
        self.assertIn(b"Password", self.client.get("/login").data)

    def test_pages_need_login(self):
        for page in ("/", "/attendance", "/report"):
            self.assertEqual(self.client.get(page).status_code, 302)


if __name__ == "__main__":
    unittest.main()
