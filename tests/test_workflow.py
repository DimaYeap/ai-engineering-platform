import json
from pathlib import Path
import subprocess
import sys
import unittest

from examples.workflow import run_workflow


class WorkflowTest(unittest.TestCase):
    def test_selects_two_distinct_roles_and_records_approval(self):
        run = run_workflow((2, 4, 6), decision='approve')
        self.assertEqual(run['result'], 12)
        self.assertEqual([x['state'] for x in run['ledger']], [
            'created', 'assigned', 'executed', 'validated', 'awaiting_approval', 'approved'])
        self.assertNotEqual(run['ledger'][1]['actor'], run['ledger'][3]['actor'])
        self.assertEqual(run['ledger'][-1]['actor'], 'simulated operator')

    def test_missing_decision_is_not_an_approval(self):
        self.assertEqual(run_workflow((1,))['ledger'][-1]['state'], 'awaiting_approval')

    def test_rejection_is_terminal_and_distinct(self):
        self.assertEqual(run_workflow((1,), decision='reject')['ledger'][-1]['state'], 'rejected')

    def test_invalid_result_never_reaches_approval(self):
        run = run_workflow((1,), decision='approve', inject_error=True)
        self.assertEqual(run['ledger'][-1]['state'], 'validation_failed')
        self.assertNotIn('awaiting_approval', [x['state'] for x in run['ledger']])

    def test_invalid_decision_and_empty_input_are_rejected(self):
        with self.assertRaises(ValueError):
            run_workflow((1,), decision='unknown')
        with self.assertRaises(ValueError):
            run_workflow(())

    def test_cli_is_deterministic(self):
        args = [sys.executable, '-B', '-m', 'examples.workflow', '--decision', 'approve']
        here = Path(__file__).resolve().parents[1]
        one = subprocess.check_output(args, cwd=here)
        self.assertEqual(one, subprocess.check_output(args, cwd=here))
        self.assertEqual(json.loads(one)['ledger'][-1]['state'], 'approved')
