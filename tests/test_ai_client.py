import io
import json
import unittest
from http.client import IncompleteRead
from urllib.error import HTTPError, URLError

from gitgen.errors import AIRequestError
from gitgen.infrastructure.ai_client import AIClient
from gitgen.models import GenerationOptions


def completed_response(text):
    return {"choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": text}}]}


class FakeOpener:
    def __init__(self, response):
        self.response = response
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        if isinstance(self.response, Exception):
            raise self.response
        data = self.response if isinstance(self.response, bytes) else json.dumps(self.response).encode()
        return io.BytesIO(data)


class AIClientTests(unittest.TestCase):
    def test_request_auth_model_parameters_and_output_extraction(self):
        opener = FakeOpener(completed_response('{"title":"fix: 수정"}'))
        client = AIClient("fake-secret", opener=opener)
        result = client.generate("prompt fake-secret", GenerationOptions(temperature=0.8, max_tokens=400))
        self.assertIn("fix:", result)
        request, timeout = opener.requests[0]
        self.assertEqual(request.full_url, "https://copa.codyssey.kr/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer fake-secret")
        payload = json.loads(request.data)
        self.assertEqual(payload["model"], "gpt-5.4-mini")
        self.assertEqual(payload["temperature"], 0.8)
        self.assertEqual(payload["max_tokens"], 400)
        self.assertEqual(set(payload), {"model", "messages", "temperature", "max_tokens"})
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertNotIn("fake-secret", payload["messages"][1]["content"])
        self.assertEqual(timeout, 45)

    def test_option_model_overrides_default_without_unsupported_fields(self):
        opener = FakeOpener(completed_response("result"))
        AIClient("key", "gpt-5.4-mini", opener=opener).generate("prompt", GenerationOptions(model="gpt-5.4"))
        payload = json.loads(opener.requests[0][0].data)
        self.assertEqual(payload["model"], "gpt-5.4")
        self.assertNotIn("reasoning_effort", payload)

    def test_error_codes_are_actionable_and_do_not_echo_body(self):
        for code in [400, 401, 403, 404, 429, 500, 302]:
            with self.subTest(code=code):
                error = HTTPError(AIClient.DEFAULT_BASE_URL, code, "error", {}, io.BytesIO(b"secret response"))
                opener = FakeOpener(error)
                with self.assertRaises(AIRequestError) as raised:
                    AIClient("key", opener=opener).generate("prompt", GenerationOptions())
                self.assertIn(str(code), str(raised.exception))
                self.assertNotIn("secret response", str(raised.exception))
                self.assertEqual(len(opener.requests), 1)

    def test_network_and_timeout_errors(self):
        for error in [URLError("internal details"), TimeoutError("internal details"), IncompleteRead(b"partial")]:
            with self.subTest(error=type(error).__name__), self.assertRaises(AIRequestError) as raised:
                AIClient("key", opener=FakeOpener(error)).generate("prompt", GenerationOptions())
            self.assertNotIn("internal details", str(raised.exception))

    def test_incomplete_response_is_not_accepted(self):
        response = {"choices": [{"finish_reason": "length", "message": {"content": "partial"}}]}
        with self.assertRaisesRegex(AIRequestError, "max-tokens"):
            AIClient("key", opener=FakeOpener(response)).generate("prompt", GenerationOptions())

    def test_invalid_json_empty_output_and_refusal(self):
        responses = [b"not json", [], {"status": "failed"}, completed_response(""),
                     {"choices": [{"finish_reason": "stop", "message": {"refusal": "refused"}}]}]
        for response in responses:
            with self.subTest(response=response), self.assertRaises(AIRequestError):
                AIClient("key", opener=FakeOpener(response)).generate("prompt", GenerationOptions())

    def test_invalid_parameters_fail_before_network(self):
        for options in [GenerationOptions(max_tokens=1), GenerationOptions(temperature=float("nan")), GenerationOptions(model="")]:
            opener = FakeOpener(completed_response("unused"))
            with self.assertRaises(AIRequestError):
                AIClient("key", opener=opener).generate("prompt", options)
            self.assertFalse(opener.requests)
