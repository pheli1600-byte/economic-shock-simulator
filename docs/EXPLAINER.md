# How this project works (plain-English walkthrough)

## The three equations
1. **IS curve (households spend):** if the *real* interest rate (nominal rate minus expected
   inflation) goes up, saving is more attractive, so people spend less and GDP falls below normal.
2. **Phillips curve (firms set prices):** when the economy runs hot, costs rise and firms raise
   prices faster. Expected future inflation matters too, because firms can't change prices every day.
3. **Taylor rule (the Fed):** raise the policy rate when inflation or output are above target.

Everything is measured as a deviation from "normal," so 0 means "no change."

## The three shocks
- **Demand (g):** something makes people spend more (stimulus checks, a confidence boom).
- **Cost-push / supply (u):** something raises prices directly (oil spike, supply-chain problems).
- **Monetary (v):** the Fed sets rates higher or lower than its usual rule says.
Each shock fades by a fixed fraction every quarter (rho).

## How it's solved (`solve_coefficients`)
Guess that output and inflation are proportional to the shock: `x = a_x × shock`, `π = a_π × shock`.
Because the shock fades at rate rho, next quarter's expected values are `rho × a_x × shock`, etc.
Plug in, and the three equations collapse to two linear equations in `a_x` and `a_π`. Solve with
numpy. The test file plugs the answer back in and checks every equation holds exactly.

## Key results to talk about
1. **Monetary shock:** a 1-point surprise hike only raises the actual policy rate ~0.35 points,
   because inflation and output fall, and the Taylor rule responds to that by cutting back.
   The real rate still rises, which is what cools the economy.
2. **Supply shock = trade-off:** inflation up, output down. The central bank has to choose.
   The trade-off chart shows that raising φπ moves you to lower inflation but higher output loss.
3. **Demand shock = no trade-off:** inflation and output move together, so fighting one fights both.
4. **Taylor principle:** φπ must be above (roughly) 1. Otherwise higher inflation *lowers* real
   rates, which boosts spending and inflation further. The model then has no unique answer.

## Questions an interviewer might ask
1. *Why do expectations matter?* Today's inflation depends on expected future inflation; credible
   policy anchors expectations.
2. *Why did inflation rise so much in 2021-22 in this framework?* A mix of supply (u) and demand (g)
   shocks; supply shocks are why the Fed faced a trade-off.
3. *What does kappa mean?* How strongly inflation reacts to a hot economy. A flatter curve (small
   kappa) means bringing inflation down costs more output.
4. *What's missing?* Investment, financial frictions, fiscal policy, open-economy effects, the
   zero lower bound, and non-rational expectations.
5. *Why Okun's law?* It's a rule of thumb linking the output gap to unemployment (about 0.5 points
   of unemployment per 1% of GDP), so results can be read in labor-market terms.
