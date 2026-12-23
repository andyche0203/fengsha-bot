import unittest
from unittest.mock import patch
import main
from datetime import datetime


class HeyboxTests(unittest.TestCase):
    def test_legacy_response(self):
        result = main.parse_heybox_payload({'result': {'score': 7.8, 'comment_stats': {'score_comment': 302, 'star_5': '56.2914'}}})
        self.assertEqual((result['rating'], result['num'], result['stars'][5]), (7.8, 302, 56.29))

    def test_failed_response(self):
        with self.assertRaises(ValueError):
            main.parse_heybox_payload({'status': 'failed', 'result': {}})

    def test_broadcast_slots(self):
        self.assertIsNone(main.broadcast_slot(datetime(2026, 12, 3, 9, 31)))
        self.assertEqual(main.broadcast_slot(datetime(2026, 12, 3, 9, 0)), '2026-12-03/09:00')
        self.assertEqual(main.broadcast_slot(datetime(2026, 12, 3, 9, 30)), '2026-12-03/09:00')
        self.assertEqual(main.broadcast_slot(datetime(2026, 12, 3, 12, 0)), '2026-12-03/12:00')
        self.assertEqual(main.broadcast_slot(datetime(2026, 12, 3, 18, 0)), '2026-12-03/18:00')
        self.assertIsNone(main.broadcast_slot(datetime(2026, 12, 5, 9, 0)))
        self.assertIsNone(main.broadcast_slot(datetime(2026, 12, 3, 22)))

    def test_scheduled_duplicate_does_not_send(self):
        with patch('main.broadcast_slot', return_value='slot'), patch('main.load_state', return_value={'last_broadcast_slot': 'slot'}), patch('main.fetch_steam') as fetch, patch('main.push_wecom') as send:
            main.run_once(scheduled=True)
            fetch.assert_not_called()
            send.assert_not_called()

    def test_failed_send_does_not_save_slot(self):
        with patch('main.broadcast_slot', return_value='slot'), patch('main.load_state', return_value={}), patch('main.fetch_steam', return_value={'ok': False, 'err': 'x'}), patch('main.fetch_heybox', return_value={'ok': False, 'err': 'x'}), patch('main.push_wecom', side_effect=RuntimeError('failed')), patch('main.save_state') as save:
            with self.assertRaises(RuntimeError):
                main.run_once()
            save.assert_not_called()

    def test_partial_send_retries_only_failed_users(self):
        with patch.dict('os.environ', {'WECOM_CORPID': 'c', 'WECOM_AGENTID': '1', 'WECOM_SECRET': 's', 'WECOM_TOUSERS': 'A,B'}), patch('main.get_wecom_token', return_value='token'), patch('main.send_wecom', side_effect=[None, RuntimeError('failed')]):
            sent, failures = main.push_wecom('message')
        self.assertEqual(sent, ['A'])
        self.assertIn('B: failed', failures)


if __name__ == '__main__':
    unittest.main()
