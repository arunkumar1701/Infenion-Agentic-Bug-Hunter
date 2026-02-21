import unittest
from agents.input_processor import InputProcessorAgent

class TestInputProcessor(unittest.TestCase):
    def setUp(self):
        self.agent = InputProcessorAgent()
        
    def test_line_numbering(self):
        code = "line1\nline2\nline3"
        state = {"code_id": "test", "code": code}
        
        result = self.agent.execute(state)
        
        numbered_code = result.get('line_numbered_code')
        self.assertIn("  1 | line1", numbered_code)
        self.assertIn("  2 | line2", numbered_code)
        self.assertIn("  3 | line3", numbered_code)
        
    def test_empty_code(self):
        state = {"code_id": "test", "code": ""}
        result = self.agent.execute(state)
        # Should return state unchanged mostly, or handle gracefully
        self.assertEqual(result.get('code'), "")

if __name__ == '__main__':
    unittest.main()
