"""Unit tests for helloworld.py (standard library only).

Run from the repository root with:  python3 -m unittest -v
"""
import unittest

import helloworld


def _event(*names):
    return {"multiValueQueryStringParameters": {"name": list(names)}}


class BuildMessageTests(unittest.TestCase):
    def test_without_event_returns_greeting(self):
        self.assertEqual(helloworld._build_message(None), "Hello World")
        self.assertEqual(helloworld._build_message({}), "Hello World")

    def test_without_name_parameter_returns_greeting(self):
        self.assertEqual(helloworld._build_message({"multiValueQueryStringParameters": None}), "Hello World")
        self.assertEqual(helloworld._build_message(_event()), "Hello World")

    def test_name_is_appended(self):
        self.assertEqual(helloworld._build_message(_event("Lars")), "Hello World, Lars")

    def test_only_first_name_value_is_used(self):
        self.assertEqual(helloworld._build_message(_event("Lars", "Sven")), "Hello World, Lars")

    def test_name_is_trimmed(self):
        self.assertEqual(helloworld._build_message(_event("  Lars  ")), "Hello World, Lars")

    def test_blank_name_returns_greeting(self):
        self.assertEqual(helloworld._build_message(_event("")), "Hello World")
        self.assertEqual(helloworld._build_message(_event("   ")), "Hello World")

    def test_name_is_truncated_to_max_length(self):
        long_name = "a" * (helloworld.MAX_NAME_LENGTH + 50)
        message = helloworld._build_message(_event(long_name))
        self.assertEqual(message, "Hello World, " + "a" * helloworld.MAX_NAME_LENGTH)

    def test_truncation_is_applied_before_trimming(self):
        name = "a" * (helloworld.MAX_NAME_LENGTH - 1) + " " + "bbb"
        message = helloworld._build_message(_event(name))
        self.assertEqual(message, "Hello World, " + "a" * (helloworld.MAX_NAME_LENGTH - 1))


class HandleTests(unittest.TestCase):
    def test_success_response(self):
        response = helloworld.handle(_event("Lars"), None)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(response["body"], "Hello World, Lars")
        self.assertEqual(response["headers"], {"Access-Control-Allow-Origin": "*"})

    def test_success_response_without_name(self):
        response = helloworld.handle({}, None)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(response["body"], "Hello World")

    def test_invalid_event_returns_500(self):
        # A non-string value makes slicing fail; the handler must not raise.
        response = helloworld.handle(_event(None), None)
        self.assertEqual(response["statusCode"], 500)
        self.assertEqual(response["body"], "error")
        self.assertEqual(response["headers"], {"Access-Control-Allow-Origin": "*"})


if __name__ == "__main__":
    unittest.main()
