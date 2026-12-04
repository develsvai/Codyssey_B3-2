import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from gitgen.cli import parse_request
from gitgen.config import load_settings
from gitgen.errors import ConfigurationError
from gitgen.infrastructure.ai_client import AIClient
from test_ai_client import FakeOpener, completed_response

ROOT = Path(__file__).resolve().parents[1]


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="gitgen-config-")
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.environment = patch.dict(os.environ, {}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_existing_key_alias_and_repr(self):
        (self.root / ".env.local").write_text('API_KEY = "fake-legacy-key"\n')
        settings = load_settings(self.root)
        self.assertEqual(settings.api_key, "fake-legacy-key")
        self.assertNotIn("fake-legacy-key", repr(settings))
        self.assertFalse(os.environ)

    def test_source_priority_takes_precedence_over_alias_name(self):
        (self.root / ".env").write_text("OPENAI_API_KEY=base\n")
        (self.root / ".env.local").write_text("API_KEY=local\nAI_MODEL=local-model\n")
        self.assertEqual(load_settings(self.root).api_key, "local")
        os.environ["AI_API_KEY"] = "environment"
        self.assertEqual(load_settings(self.root).api_key, "environment")
        os.environ["AI_API_KEY"] = ""
        with self.assertRaises(ConfigurationError):
            load_settings(self.root)

    def test_missing_key_and_invalid_timeout(self):
        with self.assertRaises(ConfigurationError):
            load_settings(self.root)
        os.environ["OPENAI_API_KEY"] = "dummy"
        for value in ["nan", "inf", "0", "invalid"]:
            os.environ["AI_TIMEOUT_SECONDS"] = value
            with self.subTest(value=value), self.assertRaises(ConfigurationError):
                load_settings(self.root)

    def test_codyssey_endpoint_default_and_url_validation(self):
        os.environ["API_KEY"] = "dummy"
        self.assertEqual(load_settings(self.root).base_url, "https://copa.codyssey.kr/v1")
        os.environ["AI_BASE_URL"] = "https://copa.codyssey.kr/"
        self.assertEqual(load_settings(self.root).base_url, "https://copa.codyssey.kr/v1")
        for url in ["http://example.com/v1", "https://user:secret@example.com/v1", "https://example.com/v1?key=secret", "https://copa.codyssey.kr/v1/chat/completions", "https://example.com:invalid/v1"]:
            os.environ["AI_BASE_URL"] = url
            with self.subTest(url=url), self.assertRaises(ConfigurationError):
                load_settings(self.root)


class CLITests(unittest.TestCase):
    def test_options(self):
        request = parse_request(["pr", "--temperature", "0.7", "--max-tokens", "600", "--no-safe-mode", "--context", "버그 수정"])
        self.assertEqual(request.options.temperature, 0.7)
        self.assertEqual(request.options.max_tokens, 600)
        self.assertFalse(request.options.safe_mode)
        self.assertEqual(request.options.context, "버그 수정")

    def test_help_missing_key_and_bad_options_exit_codes(self):
        with tempfile.TemporaryDirectory(prefix="gitgen-cli-") as directory:
            env = {key: value for key, value in os.environ.items() if key not in {"API_KEY", "AI_API_KEY", "OPENAI_API_KEY"}}
            cases = [(["--help"], 0), (["commit", "--help"], 0), (["pr", "--help"], 0),
                     (["commit"], 1), (["commit", "--max-tokens", "0"], 2), (["pr", "--temperature", "nan"], 2)]
            for args, code in cases:
                result = subprocess.run([sys.executable, str(ROOT / "main.py"), *args], cwd=directory, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, code, args)
                self.assertNotIn("Traceback", result.stderr)

    def test_end_to_end_git_config_service_rest_response_and_cli(self):
        with tempfile.TemporaryDirectory(prefix="gitgen-e2e-") as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / ".gitignore").write_text(".env.local\n")
            (root / ".env.local").write_text("API_KEY=fake-e2e-key\n")
            (root / "app.py").write_text("print('hello')\n")
            subprocess.run(["git", "-C", str(root), "add", "app.py"], check=True)
            cases = [
                ("commit", '{"title":"feat: 인사 출력","body":"- 인사 출력 추가"}', "Commit Message"),
                ("pr", '{"title":"feat: 인사 출력","body":"## Why\\n- 확인 필요\\n## What\\n- 인사 출력\\n## How to Test\\n- python app.py 실행"}', "## How to Test"),
            ]
            for command, response, expected in cases:
                opener = FakeOpener(completed_response(response))
                client = AIClient("fake-e2e-key", opener=opener)
                output = io.StringIO()
                with patch("gitgen.cli.Path.cwd", return_value=root), patch.dict(os.environ, {"OPENAI_API_KEY": "fake-e2e-key"}), patch("main.AIClient", return_value=client), contextlib.redirect_stdout(output), contextlib.redirect_stderr(io.StringIO()):
                    code = main.main([command])
                self.assertEqual(code, 0)
                self.assertIn(expected, output.getvalue())
                self.assertNotIn("fake-e2e-key", output.getvalue())
                self.assertEqual(len(opener.requests), 1)
