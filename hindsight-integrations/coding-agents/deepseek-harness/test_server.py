"""Check model routing and the two long-context profiles without provider credentials."""
import unittest

from server import server_environment


class ServerProfiles(unittest.TestCase):
    def test_switching_routes_pairs_the_endpoint_and_credential(self):
        env = {
            "DEEPSEEK_API_KEY": "deepseek-fixture",
            "QWEN_API_KEY": "qwen-fixture",
            "QWEN_BASE_URL": "http://127.0.0.1:8080/v1",
            "QWEN_MODEL": "locally-served-qwen",
            "HINDSIGHT_API_LLM_BASE_URL": "http://stale.invalid/v1",
            "HINDSIGHT_API_LLM_API_KEY": "stale-fixture",
        }
        ds = server_environment("deepseek", env)
        self.assertEqual(ds["HINDSIGHT_API_LLM_BASE_URL"], "https://api.deepseek.com")
        self.assertEqual(ds["PYTHON_DOTENV_DISABLED"], "1")
        self.assertEqual(ds["HINDSIGHT_API_LLM_MODEL"], "deepseek-flash")
        self.assertEqual(ds["HINDSIGHT_API_LLM_API_KEY"], env["DEEPSEEK_API_KEY"])
        self.assertEqual(ds["HINDSIGHT_API_REFLECT_MAX_CONTEXT_TOKENS"], "524288")
        qwen = server_environment("qwen", env)
        self.assertEqual(qwen["HINDSIGHT_API_LLM_BASE_URL"], env["QWEN_BASE_URL"])
        self.assertEqual(qwen["HINDSIGHT_API_LLM_MODEL"], env["QWEN_MODEL"])
        self.assertEqual(qwen["HINDSIGHT_API_LLM_API_KEY"], env["QWEN_API_KEY"])

    def test_open_weight_profile_fits_native_context_and_respects_overrides(self):
        qwen = server_environment("qwen", {"HINDSIGHT_API_RECALL_MAX_TOKENS": "40960"})
        self.assertEqual(qwen["HINDSIGHT_API_LLM_MODEL"], "Qwen/Qwen3.8-Flash-Next")
        self.assertEqual(qwen["HINDSIGHT_API_LLM_API_KEY"], "local")
        self.assertEqual(qwen["HINDSIGHT_API_RECALL_MAX_TOKENS"], "40960")
        used = int(qwen["HINDSIGHT_API_REFLECT_MAX_CONTEXT_TOKENS"])
        used += int(qwen["HINDSIGHT_API_REFLECT_MAX_COMPLETION_TOKENS"])
        self.assertLess(used, 262144)
