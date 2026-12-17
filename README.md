# Economic Shock Simulator

[![CI](https://github.com/pheli1600-byte/economic-shock-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/pheli1600-byte/economic-shock-simulator/actions/workflows/ci.yml)

What happens to GDP, inflation, unemployment and interest rates when the Fed surprises markets, oil
prices spike, or the government sends out stimulus checks? This interactive app solves the standard
three-equation New Keynesian model used in macro courses and central banks, and lets you change both
the shocks and how aggressively the central bank responds.

![Impulse responses](docs/impulse_responses.png)

## The model

| Equation | Meaning |
|---|---|
| **IS curve** `x = E[x'] − (1/σ)(i − E[π']) + g` | Higher real interest rates reduce spending |
| **Phillips curve** `π = βE[π'] + κx + u` | A hot economy pushes up inflation |
| **Taylor rule** `i = φπ·π + φx·x + v` | The central bank raises rates when inflation or output are high |

`x` = output gap, `π` = inflation, `i` = policy rate; `g`, `u`, `v` are demand, supply (cost-push) and
monetary shocks that fade over time. Unemployment comes from Okun's law. The model is solved exactly
with the method of undetermined coefficients (each shock reduces to a 2×2 linear system), and a unit
test plugs the solution back into all three equations to confirm it.

## What it shows

- **Rate hikes work through real rates.** A surprise 1-point hike lowers output and inflation. The
  policy rate itself ends up rising only about 0.35 points, because falling inflation feeds back
  through the Taylor rule. That's a well-known (and initially surprising) result.
- **Supply shocks create a trade-off.** An oil-price spike raises inflation *and* lowers output.
  A tougher central bank cuts inflation but deepens the recession.
- **Demand shocks don't.** Fighting inflation harder after a demand shock stabilizes both inflation
  and output: the "divine coincidence."
- **The Taylor principle.** If the central bank raises rates less than one-for-one with inflation,
  the model has no unique stable outcome; the app explains why instead of showing a result.

![Policy trade-off](docs/policy_tradeoff.png)

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py         # interactive app with preset scenarios
python run_scenarios.py      # text report + charts
pytest -q                    # 10 tests
```

## Project layout

```
shocksim/model.py   the model, solver, impulse responses, policy trade-off
app.py              Streamlit front end
run_scenarios.py    command-line report
tests/              equation checks, Taylor principle, signs, trade-offs
docs/EXPLAINER.md   plain-English walkthrough
```

## Calibration and limitations

Quarterly calibration close to Galí (2015), *Monetary Policy, Inflation, and the Business Cycle*,
ch. 3: β = 0.99, σ = 1, κ = 0.17, φπ = 1.5, φx = 0.125. This is a teaching model: no
investment, government debt, banks, or open-economy trade channel, and expectations are fully
rational. Numbers show direction and relative size, not a forecast.

## License

MIT
