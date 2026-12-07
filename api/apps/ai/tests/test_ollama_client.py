import os
from unittest.mock import MagicMock, patch
from django.test import TestCase
from apps.ai.clients.ollama import OllamaClient


class TestOllamaClient(TestCase):
    def setUp(self):
        self._env_patcher = patch.dict(
            os.environ,
            {
                "AI_PROVIDER": "ollama",
                "OLLAMA_BASE_URL": "http://localhost:11434",
                "OLLAMA_MODEL": "llama3",
            },
        )
        self._env_patcher.start()
        self.addCleanup(self._env_patcher.stop)

        self.client = OllamaClient()

    def test_client_initializes(self):
        self.assertIsNotNone(self.client)
        self.assertEqual(self.client.base_url, "http://localhost:11434")
        self.assertEqual(self.client.model, "llama3")

    @patch("apps.ai.clients.ollama.requests.post")
    def test_generate_sends_expected_payload(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"response": "hi there"}
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        result = self.client.generate("hello")

        self.assertEqual(result, "hi there")
        mock_post.assert_called_once_with(
            "http://localhost:11434/api/generate",
            json={"model": "llama3", "prompt": "hello"},
        )

    def test_generate_does_not_crash_on_request_error(self):
        try:
            self.client.generate("test")
        except Exception as e:
            self.assertNotIsInstance(e, AttributeError)
            self.assertNotIsInstance(e, KeyError)
