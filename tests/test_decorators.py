import unittest
from closure6.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def foo():
            return 1
        foo(); foo()
        self.assertEqual(foo.call_count, 2)

    def test_retry(self):
        attempts = {"n": 0}
        @retry(times=3)
        def flaky():
            attempts["n"] += 1
            if attempts["n"] < 3:
                raise ValueError("fail")
            return "ok"
        self.assertEqual(flaky(), "ok")
        self.assertEqual(attempts["n"], 3)