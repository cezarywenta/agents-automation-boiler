import pytest
from engineering.simulator import Scenario, Simulation, suite


@pytest.mark.parametrize(('scenario', 'approved', 'expected', 'attempts'), [
    (Scenario.HAPPY, False, 'deployed', 1),
    (Scenario.REPAIR, False, 'deployed', 2),
    (Scenario.SECURITY, False, 'blocked', 3),
    (Scenario.STALE, False, 'blocked', 3),
    (Scenario.APPROVAL, False, 'approval_required', 0),
    (Scenario.APPROVAL, True, 'deployed', 1),
    (Scenario.ROLLBACK, False, 'rolled_back', 1),
])
def test_scenarios(scenario, approved, expected, attempts):
    report = Simulation(scenario, approved).run()
    assert report['status'] == expected
    assert report['metrics']['attempts'] == attempts
    assert (report['deployed'] != 'baseline') == (expected == 'deployed')
    assert all(e['trace_id'] == report['trace_id'] for e in report['events'])
    assert any(e['stage'] == 'cd.promote' for e in report['events']) == (expected == 'deployed')


def test_reproducible():
    assert Simulation(Scenario.REPAIR).run() == Simulation(Scenario.REPAIR).run()


def test_budget():
    with pytest.raises(ValueError):
        Simulation(Scenario.HAPPY, budget=0).run()
    assert Simulation(Scenario.REPAIR, budget=1).run()['status'] == 'blocked'


def test_single_use():
    sim = Simulation(Scenario.HAPPY)
    sim.run()
    with pytest.raises(ValueError):
        sim.run()


def test_suite(tmp_path):
    assert len(suite(tmp_path)) == 7
    assert len(list(tmp_path.glob('*.json'))) == 7
