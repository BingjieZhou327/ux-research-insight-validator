"""Test prompt isolation and failure paths with offline, synthetic responses."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import semantic_probe as probe


class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.data = probe.load_examples()
        self.request, self.lookup = probe.public_input(self.data)
        self.reply = dict.fromkeys(self.lookup, "context")

    def test_only_claim_speaker_and_neutral_turns_reach_model(self):
        self.assertEqual(set(self.request), {"speaker", "claim", "interviews"})
        for group in self.request["interviews"]:
            for row in group:
                self.assertEqual(set(row), {"token", "answer"})
        self.assertEqual(len(self.lookup), sum(len(c["turns"]) for c in self.data["scenarios"]))
        for case in self.data["scenarios"]:
            for key in ("annotations", "title", "id"):
                case[key] = "MODEL_MUST_NOT_SEE"
        self.assertEqual(probe.public_input(self.data)[0], self.request)

    def test_repeated_source_ids_are_scoped_to_their_interviews(self):
        self.reply["R04"] = "support"
        self.reply["R06"] = "counter"
        self.reply["R08"] = "support"
        self.reply["R09"] = "counter"
        rows = probe.compare(self.data, self.lookup, self.reply)
        self.assertEqual([r["cited_turn_only"] for r in rows], ["insufficient"] * 4)
        self.assertEqual([r["all_turns"]["status"] for r in rows],
                         ["insufficient", "supported", "contradicted", "mixed"])

    def test_predictions_not_replaced_with_preassigned_labels(self):
        rows = probe.compare(self.data, self.lookup, self.reply)
        self.assertTrue(all(r["all_turns"]["status"] == "insufficient" for r in rows))

    def test_missing_duplicate_extra_invalid_and_free_text_rejected(self):
        missing = dict(self.reply)
        del missing["R02"]
        answer = json.dumps(self.reply)
        for raw in (json.dumps(missing), '{"R01":"support",' + answer[1:],
                    json.dumps({**self.reply, "R10": "support"}),
                    json.dumps({**self.reply, "R02": "maybe"}), "PRIVATE_TEST_MARKER"):
            with self.subTest(length=len(raw)), self.assertRaises(probe.Stop):
                probe.parse_response(raw, self.lookup)
        self.assertEqual(probe.parse_response(answer, self.lookup), self.reply)

    def test_changed_file_never_reaches_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "changed.json"
            changed.write_text('{"note":"PRIVATE_TEST_MARKER"}')
            with patch.object(probe, "ROOT", Path(directory)), \
                    patch.object(probe.full_scan, "EXAMPLES", changed), \
                    patch.object(probe, "privacy_check"), patch.object(probe, "invoke") as call, \
                    patch.object(probe, "record_run") as log:
                self.assertEqual(probe.run(True), 1)
                self.assertNotIn("PRIVATE_TEST_MARKER", str(log.call_args))
                call.assert_not_called()

    def test_preview_has_no_prediction_or_model_request(self):
        with patch.object(probe, "privacy_check"), patch.object(probe, "invoke") as call, \
                patch.object(probe, "record_run") as log:
            self.assertEqual(probe.run(False), 0)
            audit = log.call_args.args[4]
            self.assertEqual(audit["status"], "preview")
            self.assertNotIn("results", audit)
            call.assert_not_called()

    @patch("builtins.print")
    def test_cli_mock_gets_only_approved_input_and_no_account_metadata_in_audit(self, output):
        calls = []

        def fake(argv, **kwargs):
            self.assertNotIn("PRIVATE_TEST_MARKER", kwargs["env"])
            self.assertFalse((Path(kwargs["cwd"]) / "data").exists())
            calls.append(argv)
            if argv[1] == "auth":
                text = json.dumps({"authMethod": "claude.ai", "email": "PRIVATE_TEST_MARKER"})
            elif argv[1] == "--help":
                text = "--safe-mode"
            else:
                self.assertEqual(json.loads(kwargs["input"]), self.request)
                self.assertEqual(argv[argv.index("--tools") + 1], "")
                self.assertIn("--strict-mcp-config", argv)
                text = json.dumps({"subtype": "success", "is_error": False,
                                   "result": json.dumps(self.reply), "session_id": "PRIVATE_TEST_MARKER"})
            return subprocess.CompletedProcess(argv, 0, text, "")

        with patch.dict(os.environ, {"PRIVATE_TEST_MARKER": "no"}), \
                patch.object(probe, "privacy_check"), patch.object(probe, "record_run") as log, \
                patch.object(probe.shutil, "which", return_value="/mock/claude"), \
                patch.object(probe.subprocess, "run", side_effect=fake):
            self.assertEqual(probe.run(True), 0)
            self.assertEqual(sum("-p" in argv for argv in calls), 1)
            self.assertNotIn("PRIVATE_TEST_MARKER", str(log.call_args))
            self.assertEqual(json.loads(log.call_args.args[4]["raw_model_text"]), self.reply)

    def test_unexpected_login_or_invalid_output_stops(self):
        with patch.object(probe, "privacy_check"), patch.object(probe, "record_run") as log, \
                patch.object(probe.shutil, "which", return_value="/mock/claude"), \
                patch.object(probe.subprocess, "run") as call:
            call.return_value = subprocess.CompletedProcess([], 0, '{"authMethod":"api_key"}')
            self.assertEqual(probe.run(True), 1)
            self.assertEqual(call.call_count, 1)
            self.assertFalse(log.call_args.args[4]["request_attempted"])
            with patch.object(probe, "invoke", return_value="PRIVATE_TEST_MARKER"):
                self.assertEqual(probe.run(True), 1)
                self.assertNotIn("results", log.call_args.args[4])
                self.assertNotIn("PRIVATE_TEST_MARKER", str(log.call_args))
