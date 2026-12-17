import numpy as np
import pytest

from shocksim import Params, impulse_response, is_determinate, policy_tradeoff, solve_coefficients


def residuals(p: Params, shock: str):
    """Plug the solution back into all three equations; should be ~0."""
    rho = getattr(p, f"rho_{shock}")
    a_x, a_pi = solve_coefficients(p, rho, shock)
    g = 1.0 if shock == "demand" else 0.0
    u = 1.0 if shock == "cost_push" else 0.0
    v = 1.0 if shock == "monetary" else 0.0
    x, pi = a_x, a_pi
    ex, epi = rho * a_x, rho * a_pi
    i = p.phi_pi * pi + p.phi_x * x + v
    is_curve = x - (ex - (i - epi) / p.sigma + g)
    phillips = pi - (p.beta * epi + p.kappa * x + u)
    return is_curve, phillips


@pytest.mark.parametrize("shock", ["demand", "cost_push", "monetary"])
def test_solution_satisfies_model_equations(shock):
    for p in [Params(), Params(kappa=0.05, sigma=2.0), Params().with_policy(3.0, 0.5)]:
        r1, r2 = residuals(p, shock)
        assert abs(r1) < 1e-12 and abs(r2) < 1e-12


def test_taylor_principle():
    assert is_determinate(Params().with_policy(1.5, 0.125))
    assert not is_determinate(Params().with_policy(0.8, 0.0))
    with pytest.raises(ValueError):
        impulse_response(Params().with_policy(0.8, 0.0), {"monetary": 1.0})


def test_monetary_tightening_signs():
    irf = impulse_response(Params(), {"monetary": 1.0}).iloc[0]
    assert irf["output_gap_pct"] < 0
    assert irf["inflation_annual_pct"] < 0
    assert irf["real_rate_annual_pct"] > 0
    assert irf["unemployment_change_pct"] > 0
    # Classic result: the policy rate rises by LESS than the shock, because
    # lower inflation and output feed back through the Taylor rule.
    assert 0 < irf["policy_rate_annual_pct"] < 1.0


def test_cost_push_is_stagflationary():
    irf = impulse_response(Params(), {"cost_push": 1.0}).iloc[0]
    assert irf["inflation_annual_pct"] > 0
    assert irf["output_gap_pct"] < 0


def test_responses_fade_out():
    irf = impulse_response(Params(), {"demand": 1.0, "cost_push": 1.0}, quarters=80)
    assert abs(irf["output_gap_pct"].iloc[-1]) < 1e-5


def test_linearity_shocks_add_up():
    p = Params()
    both = impulse_response(p, {"demand": 0.5, "monetary": 1.0})
    a = impulse_response(p, {"demand": 0.5})
    b = impulse_response(p, {"monetary": 1.0})
    np.testing.assert_allclose(both["output_gap_pct"], a["output_gap_pct"] + b["output_gap_pct"])


def test_divine_coincidence_for_demand_shocks():
    # Responding harder to inflation stabilizes BOTH inflation and output.
    t = policy_tradeoff(Params(), "demand", 1.0)
    assert t["inflation_loss"].is_monotonic_decreasing
    assert t["output_loss"].is_monotonic_decreasing


def test_tradeoff_for_supply_shocks():
    # With a cost-push shock, fighting inflation harder costs more output.
    t = policy_tradeoff(Params(), "cost_push", 1.0)
    assert t["inflation_loss"].is_monotonic_decreasing
    assert t["output_loss"].is_monotonic_increasing
