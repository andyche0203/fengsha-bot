import unittest
from unittest.mock import patch
import main


class HeyboxTests(unittest.TestCase):
    def test_legacy_response(self):
        result = main.parse_heybox_payload({'result': {'score': 7.8, 'comment_stats': {'score_comment': 302, 'star_5': '56.2914'}}})
        self.assertEqual((result['rating'], result['num'], result['stars'][5]), (7.8, 302, 56.29))

    def test_failed_response(self):
        with self.assertRaises(ValueError):
            main.parse_heybox_payload({'status': 'failed', 'result': {}})


if __name__ == '__main__':
    unittest.main()
