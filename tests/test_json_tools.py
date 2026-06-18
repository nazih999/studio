import unittest

from studio.json_tools import loads_jsonish


class JsonToolsTest(unittest.TestCase):
    def test_loads_direct_json(self):
        self.assertEqual(loads_jsonish('{"a": 1}')["a"], 1)

    def test_loads_fenced_json(self):
        value = loads_jsonish('```json\n{"ok": true}\n```')
        self.assertTrue(value["ok"])

    def test_loads_embedded_json(self):
        value = loads_jsonish('Here is it: {"items": [1, 2, 3]} done')
        self.assertEqual(value["items"], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
