"""Offline demonstration with invented timestamps; not the deployed collector."""
import json


def reading_state(observed_at: int | None, now: int, max_age: int) -> str:
    """Classify a sample, not the underlying machine's power or health."""
    if max_age < 0:
        raise ValueError('max_age must not be negative')
    if observed_at is None or observed_at > now:
        return 'unknown'
    return 'available' if now - observed_at <= max_age else 'stale'


def main() -> None:
    fixture = {'fresh-sample': 90, 'old-sample': 50,
               'missing-sample': None, 'future-sample': 110}
    print(json.dumps({key: reading_state(stamp, 100, 30)
                      for key, stamp in fixture.items()}, sort_keys=True))


if __name__ == '__main__':
    main()
