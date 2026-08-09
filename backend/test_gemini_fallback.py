import importlib
import os
import sys
import unittest
from unittest.mock import patch


class GeminiServiceFallbackTests(unittest.TestCase):
    def test_missing_api_key_returns_fallback_tasks(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GEMINI_API_KEY", None)
            sys.modules.pop("backend.gemini_service", None)

            from backend import gemini_service

            module = importlib.reload(gemini_service)
            result = module.analyze_document(
                "backend/__init__.py",
                "text/plain"
            )

            self.assertIn("tasks", result)
            self.assertIsInstance(result["tasks"], list)
            self.assertTrue(result["tasks"])


if __name__ == "__main__":
    unittest.main()
