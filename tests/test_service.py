import json
import unittest

from gitgen.errors import AIRequestError, GitgenError, OutputValidationError
from gitgen.models import ChangeSet, FileChange, GenerationOptions
from gitgen.service import GenerationService


class FakeGit:
    def __init__(self, changes):
        self.changes = changes

    def collect_changes(self):
        return self.changes


class FakeAI:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.prompts = []
        self.options = []

    def generate(self, prompt, options):
        self.prompts.append(prompt)
        self.options.append(options)
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.changes = ChangeSet((FileChange("app.py", '+API_KEY="secret-value"\n+print(1)'),))
        self.options = GenerationOptions(context="user@example.com 오류 수정")

    def service(self, responses, changes=None):
        ai = FakeAI(responses)
        return GenerationService(FakeGit(self.changes if changes is None else changes), ai), ai

    def test_no_changes_means_no_request(self):
        service, ai = self.service([], ChangeSet(()))
        self.assertIsNone(service.generate_commit(self.options))
        self.assertFalse(ai.prompts)

    def test_all_excluded_fails_without_request(self):
        service, ai = self.service([], ChangeSet((FileChange(".env.local", "secret"),)))
        with self.assertRaises(GitgenError):
            service.generate_pr(self.options)
        self.assertFalse(ai.prompts)

    def test_success_masks_diff_and_context_and_passes_options(self):
        service, ai = self.service(['{"title":"fix: 오류 수정","body":"- 오류 처리"}'])
        self.assertEqual(service.generate_commit(self.options).title, "fix: 오류 수정")
        self.assertEqual(len(ai.prompts), 1)
        self.assertNotIn("secret-value", ai.prompts[0])
        self.assertNotIn("user@example.com", ai.prompts[0])
        self.assertIs(ai.options[0], self.options)

    def test_invalid_output_regenerates_once(self):
        service, ai = self.service(['{"title":"' + "x" * 73 + '"}', '{"title":"fix: 수정"}'])
        self.assertEqual(service.generate_commit(self.options).title, "fix: 수정")
        self.assertEqual(len(ai.prompts), 2)
        self.assertIn("72", ai.prompts[1])

    def test_twice_invalid_fails_and_never_prints_raw_response(self):
        service, ai = self.service(["secret invalid response", "secret invalid response"])
        with self.assertRaises(OutputValidationError) as raised:
            service.generate_pr(self.options)
        self.assertNotIn("secret invalid response", str(raised.exception))
        self.assertEqual(len(ai.prompts), 2)

    def test_api_failure_has_no_automatic_retry(self):
        service, ai = self.service([AIRequestError("인증 실패")])
        with self.assertRaises(AIRequestError):
            service.generate_commit(self.options)
        self.assertEqual(len(ai.prompts), 1)

    def test_valid_pr_and_api_count_logged(self):
        response = json.dumps({"title": "fix: 수정", "body": "## Why\n- 확인 필요\n## What\n- 수정\n## How to Test\n- 확인"})
        service, _ = self.service([response])
        with self.assertLogs("gitgen.service", level="INFO") as logs:
            self.assertEqual(service.generate_pr(self.options).title, "fix: 수정")
        self.assertTrue(any("호출 횟수: 1" in line for line in logs.output))
