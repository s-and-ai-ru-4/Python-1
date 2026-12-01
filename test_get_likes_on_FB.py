import io
import json
import unittest

import get_likes_on_FB


def make_fetcher(payload: dict):
    def _fetcher(url: str):
        return io.StringIO(json.dumps(payload))
    return _fetcher


class TestGetLikesOnFB(unittest.TestCase):
    def test_smallest_valid_input(self):
        # Line 24-36: 1 post without shares or likes -> shares=0, likes=0
        payload = {"data": [{"created_time": "2026-12-01T09:00:00+0000"}]}
        expected = [
            {"id": 1, "time": "09:00:00", "date": "12-01", "year": "2026", "shares": 0, "likes": 0}
        ]
        actual = get_likes_on_FB.get_likes_on_fb("user1", fetcher=make_fetcher(payload))
        self.assertEqual(actual, expected)

    def test_ordinary_input(self):
        payload = {
            "data": [
                {
                    "created_time": "2026-11-15T14:30:00+0000",
                    "shares": {"count": 4},
                    "likes": {"count": 12},
                }
            ]
        }
        expected = [
            {"id": 1, "time": "14:30:00", "date": "11-15", "year": "2026", "shares": 4, "likes": 12}
        ]
        actual = get_likes_on_FB.get_likes_on_fb("user2", fetcher=make_fetcher(payload))
        self.assertEqual(actual, expected)

    def test_repeatability_and_input_isolation(self):
        payload_a = {"data": [{"created_time": "2026-12-01T09:00:00+0000"}]}
        payload_b = {
            "data": [
                {
                    "created_time": "2026-11-15T14:30:00+0000",
                    "shares": {"count": 4},
                    "likes": {"count": 12},
                }
            ]
        }
        res1 = get_likes_on_FB.get_likes_on_fb("user1", fetcher=make_fetcher(payload_a))
        res2 = get_likes_on_FB.get_likes_on_fb("user1", fetcher=make_fetcher(payload_a))
        _ = get_likes_on_FB.get_likes_on_fb("user2", fetcher=make_fetcher(payload_b))
        res3 = get_likes_on_FB.get_likes_on_fb("user1", fetcher=make_fetcher(payload_a))
        self.assertEqual(res1, res2)
        self.assertEqual(res1, res3)


if __name__ == "__main__":
    unittest.main()
