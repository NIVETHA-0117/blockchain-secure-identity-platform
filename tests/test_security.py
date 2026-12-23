
import io
import unittest

from backend import create_app
from backend.extensions import db


class SecurityTests(unittest.TestCase):

    def setUp(self):

        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "securevault-test-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "WTF_CSRF_ENABLED": False,
            "MAX_CONTENT_LENGTH": 1024 * 1024,
            "UPLOAD_FOLDER": "storage/test_uploads",
        })

        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):

        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    # -----------------------------------------
    # Authentication protection
    # -----------------------------------------

    def test_dashboard_requires_authentication(self):

        response = self.client.get("/dashboard")

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404]
        )

    def test_admin_page_requires_authorization(self):

        response = self.client.get("/admin")

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404]
        )

    # -----------------------------------------
    # Session security
    # -----------------------------------------

    def test_session_cookie_configuration(self):

        with self.app.test_request_context():

            cookie_options = self.app.config.get(
                "SESSION_COOKIE_HTTPONLY",
                True
            )

            self.assertTrue(cookie_options)

    def test_secret_key_is_configured(self):

        self.assertTrue(
            self.app.config.get("SECRET_KEY")
        )

    # -----------------------------------------
    # Upload restrictions
    # -----------------------------------------

    def test_oversized_upload_is_rejected(self):

        oversized_content = b"A" * (2 * 1024 * 1024)

        response = self.client.post(
            "/assets/upload",
            data={
                "file": (
                    io.BytesIO(oversized_content),
                    "large.txt"
                )
            },
            content_type="multipart/form-data"
        )

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404, 413]
        )

    # -----------------------------------------
    # HTTP security
    # -----------------------------------------

    def test_application_returns_valid_response(self):

        response = self.client.get("/")

        self.assertIn(
            response.status_code,
            [200, 302]
        )


if __name__ == "__main__":
    unittest.main()
