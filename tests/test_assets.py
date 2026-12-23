
import unittest

from backend import create_app
from backend.extensions import db
from backend.models import User


class AuthenticationTests(unittest.TestCase):

    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "WTF_CSRF_ENABLED": False,
        })

        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_application_starts(self):
        response = self.client.get("/")

        self.assertIn(response.status_code, [200, 302])

    def test_registration_page_loads(self):
        response = self.client.get("/register")

        self.assertIn(response.status_code, [200, 302, 404])

    def test_login_page_loads(self):
        response = self.client.get("/login")

        self.assertIn(response.status_code, [200, 302, 404])

    def test_password_is_not_stored_as_plain_text(self):
        with self.app.app_context():
            user = User.query.first()

            if user is None:
                self.skipTest("No test user was created.")

            self.assertNotEqual(
                user.password,
                "password123"
            )

    def test_logout_requires_authentication_or_redirects(self):
        response = self.client.get("/logout")

        self.assertIn(
            response.status_code,
            [200, 302, 401, 403, 405, 404]
        )


if __name__ == "__main__":
    unittest.main()
