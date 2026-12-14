"""Synthetic, deterministic role handoff; not an LLM or the deployed ACC."""

import argparse
import json
from math import fsum

REGISTRY = (("fixture worker", "sum"), ("fixture reviewer", "validate"))


def run_workflow(values: tuple[int, ...], *, decision: str | None = None,
                 inject_error: bool = False) -> dict:
    if not values or len(values) > 100 or any(type(v) is not int or abs(v) > 1000 for v in values):
        raise ValueError('Pass 1–100 integers between -1000 and 1000.')
    if decision not in (None, 'approve', 'reject'):
        raise ValueError('Decision must be approve, reject or absent.')
    ledger = []

    def record(state: str, actor: str) -> None:
        ledger.append({'step': len(ledger) + 1, 'state': state, 'actor': actor})

    worker = next(name for name, capability in REGISTRY if capability == 'sum')
    reviewer = next(name for name, capability in REGISTRY if capability == 'validate')
    record('created', 'demo intake')
    record('assigned', worker)
    result = sum(values) + int(inject_error)
    record('executed', worker)
    if result != fsum(values):
        record('validation_failed', reviewer)
    else:
        record('validated', reviewer)
        record('awaiting_approval', 'demo gate')
        if decision is not None:
            record({'approve': 'approved', 'reject': 'rejected'}[decision], 'simulated operator')
    return {'scope': 'synthetic local demonstration', 'task': 'sum-fixture',
            'inputs': list(values), 'result': result, 'ledger': ledger}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decision', choices=('approve', 'reject'))
    parser.add_argument('--inject-error', action='store_true', help='Exercise the validation failure path.')
    args = parser.parse_args()
    run = run_workflow((2, 4, 6), decision=args.decision, inject_error=args.inject_error)
    print(json.dumps(run, indent=2))


if __name__ == '__main__':
    main()
