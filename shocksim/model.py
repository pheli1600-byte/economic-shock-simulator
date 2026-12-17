"""The three-equation New Keynesian model.

This is the standard small model of the economy taught in intermediate and
graduate macro (Gali, "Monetary Policy, Inflation, and the Business Cycle",
ch. 3). All variables are percent deviations from normal ("steady state"),
one period = one quarter.

  1. IS curve (spending):
       x_t  = E[x_t+1] - (1/sigma) * (i_t - E[pi_t+1]) + g_t
     Higher real interest rates make people save more and spend less.
     x is the output gap: how far GDP is above its normal level.

  2. Phillips curve (pricing):
       pi_t = beta * E[pi_t+1] + kappa * x_t + u_t
     When the economy runs hot, firms raise prices faster.

  3. Taylor rule (the central bank):
       i_t  = phi_pi * pi_t + phi_x * x_t + v_t
     The Fed raises rates when inflation or output is above target.

Shocks: g = demand shock, u = cost-push (supply) shock, v = monetary policy
shock. Each fades over time: shock_t = rho * shock_t-1.

Solving it
----------
Because each shock fades at a constant rate rho, the solution is also
proportional to the shock: x_t = a_x * s_t, pi_t = a_pi * s_t. Plugging that
guess into the equations (E[x_t+1] = rho * a_x * s_t, etc.) turns the model
into two linear equations in two unknowns. This is the "method of
undetermined coefficients."
"""

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

SHOCKS = ("demand", "cost_push", "monetary")


@dataclass(frozen=True)
class Params:
    beta: float = 0.99      # discount factor (quarterly)
    sigma: float = 1.0      # inverse of how willing people are to shift spending over time
    kappa: float = 0.17     # slope of the Phillips curve
    phi_pi: float = 1.5     # Taylor rule: response to inflation
    phi_x: float = 0.125    # Taylor rule: response to the output gap (0.5 annualized / 4)
    okun: float = 0.5       # Okun's law: unemployment change per 1% output gap
    rho_demand: float = 0.8
    rho_cost_push: float = 0.5
    rho_monetary: float = 0.5

    def with_policy(self, phi_pi: float, phi_x: float) -> "Params":
        return replace(self, phi_pi=phi_pi, phi_x=phi_x)


def is_determinate(p: Params) -> bool:
    """Does the model have a unique stable solution?

    The 'Taylor principle': the central bank must raise nominal rates more
    than one-for-one with inflation (roughly phi_pi > 1). Otherwise real rates
    fall when inflation rises, fueling more inflation, and expectations can
    take off in any direction. Condition from Bullard & Mitra (2002).
    """
    return p.kappa * (p.phi_pi - 1) + (1 - p.beta) * p.phi_x > 0


def solve_coefficients(p: Params, rho: float, shock: str) -> tuple[float, float]:
    """Return (a_x, a_pi): output gap and inflation per unit of shock."""
    # Unknowns [a_x, a_pi]. From the IS curve:
    #   (1 - rho) a_x + (1/sigma) (phi_x a_x + (phi_pi - rho) a_pi) = g - v/sigma
    # From the Phillips curve:
    #   -kappa a_x + (1 - beta rho) a_pi = u
    A = np.array([
        [(1 - rho) + p.phi_x / p.sigma, (p.phi_pi - rho) / p.sigma],
        [-p.kappa, 1 - p.beta * rho],
    ])
    rhs = {
        "demand": np.array([1.0, 0.0]),
        "cost_push": np.array([0.0, 1.0]),
        "monetary": np.array([-1.0 / p.sigma, 0.0]),
    }[shock]
    a_x, a_pi = np.linalg.solve(A, rhs)
    return float(a_x), float(a_pi)


def impulse_response(p: Params, shocks: dict[str, float], quarters: int = 20) -> pd.DataFrame:
    """Simulate the economy's path after one-time shocks hit in quarter 0.

    shocks: size of each shock, e.g. {"monetary": 0.25}. Units:
      monetary  - surprise change in the policy rate, annualized percentage points
      cost_push - surprise jump in inflation, annualized percentage points
      demand    - surprise boost to spending, % of GDP
    Inflation and interest rates are reported annualized (x4), like the news does.
    """
    if not is_determinate(p):
        raise ValueError("Policy violates the Taylor principle: no unique equilibrium.")

    t = np.arange(quarters)
    x = np.zeros(quarters)
    pi = np.zeros(quarters)
    v_path = np.zeros(quarters)
    expected_pi_next = np.zeros(quarters)
    for name, size in shocks.items():
        if size == 0:
            continue
        rho = getattr(p, f"rho_{name}")
        a_x, a_pi = solve_coefficients(p, rho, name)
        # Rate and inflation shocks are given annualized; the model is quarterly.
        s0 = size if name == "demand" else size / 4
        path = s0 * rho ** t
        x += a_x * path
        pi += a_pi * path
        expected_pi_next += a_pi * path * rho   # E[pi_t+1] = rho * pi from this shock
        if name == "monetary":
            v_path += path

    i = p.phi_pi * pi + p.phi_x * x + v_path
    real_rate = i - expected_pi_next

    return pd.DataFrame({
        "quarter": t,
        "output_gap_pct": x,
        "inflation_annual_pct": 4 * pi,
        "policy_rate_annual_pct": 4 * i,
        "real_rate_annual_pct": 4 * real_rate,
        "unemployment_change_pct": -p.okun * x,
    })


def policy_tradeoff(p: Params, shock: str, size: float, phi_pi_grid=None) -> pd.DataFrame:
    """How does a more aggressive central bank change outcomes?

    For a supply (cost-push) shock this traces out the classic trade-off:
    fighting inflation harder costs more output. For demand shocks there is
    no trade-off ("divine coincidence"): stabilizing inflation also
    stabilizes output.
    """
    if phi_pi_grid is None:
        phi_pi_grid = np.linspace(1.05, 4.0, 30)
    rows = []
    for phi in phi_pi_grid:
        irf = impulse_response(p.with_policy(phi, p.phi_x), {shock: size})
        rows.append({
            "phi_pi": phi,
            "output_loss": float(np.sum(irf["output_gap_pct"] ** 2)),
            "inflation_loss": float(np.sum((irf["inflation_annual_pct"] / 4) ** 2)),
            "peak_inflation": float(irf["inflation_annual_pct"].abs().max()),
            "peak_output_gap": float(irf["output_gap_pct"].abs().max()),
        })
    return pd.DataFrame(rows)
