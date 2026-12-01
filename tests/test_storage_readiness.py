import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.storage import initialize_database, check_storage
from app.main import readiness

class StorageReadinessTests(unittest.TestCase):
    def test_missing_runtime_database_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "test.db"
            with patch.dict(os.environ, {"LEADFLOW_DB_PATH": str(path)}):
                initialize_database()
                check_storage()
                self.assertEqual(readiness(), {"status": "ready"})
                path.unlink()
                with self.assertRaises(sqlite3.Error):
                    check_storage()
                self.assertEqual(readiness().status_code, 503)
                self.assertFalse(path.exists())

    def test_empty_database_is_not_ready(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "empty.db"
            path.touch()
            with patch.dict(os.environ, {"LEADFLOW_DB_PATH": str(path)}):
                self.assertEqual(readiness().status_code, 503)
