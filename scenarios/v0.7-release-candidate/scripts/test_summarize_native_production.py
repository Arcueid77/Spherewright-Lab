import unittest

from summarize_native_production import summarize


def snapshot(session, start, produced, consumed, *, crossed=False):
    return {
        'sessionId': session,
        'window': {'state': 'ready', 'crossedSessionBoundary': crossed,
                   'startGameTick': start, 'endGameTick': start + 599, 'elapsedGameTicks': 600},
        'planets': [{'planetId': 104, 'production': [
            {'itemId': 1120, 'producedCount': produced, 'consumedCount': consumed},
        ]}],
    }


class NativeProductionSummaryTests(unittest.TestCase):
    def test_excludes_overlap_and_keeps_resumed_sessions_separate(self):
        first = snapshot('a', 1000, 10, 28)
        windows = [
            snapshot('b', 2400, 8, 11),
            snapshot('a', 1300, 11, 24),
            snapshot('a', 2200, 110, 18, crossed=True),
            first,
            snapshot('a', 1600, 8, 18),
            first,
        ]
        old, new = summarize(windows, [104], [1120], wall_ticks_per_second=7.5)
        self.assertEqual([(1000, 1599), (1600, 2199)], old['windows'])
        self.assertEqual((18, 46, -28, 1200, 1, -84.0, -630.0),
                         tuple(old[key] for key in ('produced', 'consumed', 'net', 'coveredGameTicks',
                                                    'overlappingWindowsSkipped', 'netPerGameMinute',
                                                    'netPerWallHourAtObservedCadence')))
        self.assertEqual(('b', -3, 600), (new['sessionId'], new['net'], new['coveredGameTicks']))

    def test_conflicting_duplicated_window_is_unusable(self):
        with self.assertRaisesRegex(ValueError, 'Conflicting Native totals'):
            summarize([snapshot('a', 1000, 13, 18), snapshot('a', 1000, 14, 18)])
