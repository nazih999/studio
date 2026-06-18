import unittest

from studio.config import ROLE_NAMES, role_models_for_preset


class ConfigTest(unittest.TestCase):
    def test_all_roles_have_github_models(self):
        models = role_models_for_preset("github")
        self.assertEqual(set(models), set(ROLE_NAMES))

    def test_strong_uses_larger_code_model(self):
        models = role_models_for_preset("strong")
        self.assertEqual(models["manim_engineer"], "qwen2.5-coder:7b")

    def test_default_language_is_english(self):
        from studio.config import StudioConfig

        self.assertEqual(StudioConfig().language, "English")


if __name__ == "__main__":
    unittest.main()
