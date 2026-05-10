import os
import tempfile
import unittest

from amelia_commander import (
    AGENTS,
    CommanderError,
    build_claude_task,
    build_codex_task,
    build_ollama_payload,
    build_today_prompt,
    normalize_cwd,
    parse_ollama_response,
)


class AmeliaCommanderTest(unittest.TestCase):
    def test_build_ollama_payload_uses_expected_defaults(self):
        payload = build_ollama_payload("写一个计划", system="system prompt", model="local-model")

        self.assertEqual(payload["model"], "local-model")
        self.assertEqual(payload["system"], "system prompt")
        self.assertEqual(payload["prompt"], "写一个计划")
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["options"]["temperature"], 0.35)

    def test_build_ollama_payload_rejects_empty_prompt(self):
        with self.assertRaises(CommanderError):
            build_ollama_payload("   ")

    def test_parse_ollama_response_returns_trimmed_response(self):
        response = parse_ollama_response(b'{"response": "  done  "}')

        self.assertEqual(response, "done")

    def test_parse_ollama_response_rejects_invalid_json(self):
        with self.assertRaises(CommanderError):
            parse_ollama_response(b"not-json")

    def test_parse_ollama_response_rejects_empty_response(self):
        with self.assertRaises(CommanderError):
            parse_ollama_response(b'{"response": ""}')

    def test_normalize_cwd_expands_existing_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(normalize_cwd(tmp), os.path.abspath(tmp))

    def test_normalize_cwd_rejects_missing_directory(self):
        with self.assertRaises(CommanderError):
            normalize_cwd("/definitely/missing/amelia/path")

    def test_build_codex_task_adds_execution_rules(self):
        task = build_codex_task("Objective: fix login")

        self.assertIn("# Amelia OS -> Codex Task", task)
        self.assertIn("Objective: fix login", task)
        self.assertIn("Keep edits scoped", task)
        self.assertIn("Report changed files and verification", task)

    def test_build_claude_task_includes_agent_label(self):
        task = build_claude_task("content", "写一篇内容")

        self.assertIn("# Amelia OS -> Claude Task", task)
        self.assertIn(f"Role: {AGENTS['content']['label']}", task)
        self.assertIn("写一篇内容", task)

    def test_build_today_prompt_includes_daily_sections(self):
        prompt = build_today_prompt("上午修 bug，下午写内容，晚上复盘")

        self.assertIn("今日主线", prompt)
        self.assertIn("可以下放给 Codex", prompt)
        self.assertIn("可以交给 Claude", prompt)
        self.assertIn("晚上复盘问题", prompt)

    def test_build_today_prompt_rejects_empty_input(self):
        with self.assertRaises(CommanderError):
            build_today_prompt("   ")


if __name__ == "__main__":
    unittest.main()
