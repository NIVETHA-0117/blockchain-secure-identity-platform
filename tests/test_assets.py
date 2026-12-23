
import io
import unittest

from backend import create_app
from backend.extensions import db


class AssetManagementTests(unittest.TestCase):

    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "WTF_CSRF_ENABLED": False,
            "UPLOAD_FOLDER": "storage/test_uploads",
            "MAX_CONTENT_LENGTH": 5 * 1024 * 1024,
        })

        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_assets_page_requires_authentication(self):
        response = self.client.get("/assets")

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404]
        )

    def test_asset_upload_requires_authentication(self):
        response = self.client.post(
            "/assets/upload",
            data={
                "file": (
                    io.BytesIO(b"test content"),
                    "test.txt"
                )
            },
            content_type="multipart/form-data"
        )

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404]
        )

    def test_asset_download_requires_authentication(self):
        response = self.client.get("/assets/download/1")

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404]
        )

    def test_asset_deletion_requires_authentication(self):
        response = self.client.post("/assets/delete/1")

        self.assertIn(
            response.status_code,
            [302, 401, 403, 404]
        )


if __name__ == "__main__":
    unittest.main()
