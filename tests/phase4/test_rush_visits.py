from unittest import TestCase
from scripts.phase4.rush_contract import validate_visit_contract


class VisitContract(TestCase):
    def test_units_missing_quality_duplicates_window(self):
        r = dict(month=0, grid_ok=True, complete=True, approved=True, reliability=10, points={'x':12})
        baseline = dict(participant_id='fixture1', eye_id='fixture_R', month=0, nominal='baseline',
                        ez=0, ez_unit='mm2', ez_gradable=True, sp_unit='dB', sp_mean=12,
                        repeats=[dict(r, repeat_id='synthetic_a'), dict(r, repeat_id='synthetic_b')])
        follow = {k:v for k,v in baseline.items() if k not in ('sp_mean','sp_unit','repeats')}
        follow.update(month=54, nominal='48m')
        for good in (baseline, follow):
            validate_visit_contract(good, kind='synthetic')
        bad = [dict(baseline, repeats=baseline['repeats'][:1]*2), dict(baseline, ez_unit='um'),
               dict(follow, month=55), dict(follow, ez_gradable=False), dict(follow, ez=None),
               dict(follow, repeats=baseline['repeats']), dict(baseline, sp_mean=float('inf'))]
        for visit in bad:
            with self.assertRaises(ValueError):
                validate_visit_contract(visit, kind='synthetic')
        with self.assertRaises(PermissionError):
            validate_visit_contract(baseline, kind='unknown')
