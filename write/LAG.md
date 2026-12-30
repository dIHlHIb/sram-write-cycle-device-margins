# A first-order write driver through 1.08 ps

**118 ps from the first command, 122 ps from each later command.** This separate implementation changes the controller in [the finite-driver proof](DRIVER.md). Use a cap of **2.300 mA** and gain **460 mS** on each line. Give every line its own fixed time constant τ in [0,1.08] ps. Use the original 50 mV and 1 V targets and the same lumped model, geometry, line loads and disturbance budgets. On all columns except the written one keep both targets at 1 V. Use the both-high storage comparison from the final section of the finite-driver proof.

* Give the first command 78 ps of setup with all rows off. Allow 10 ps rise and a continuous 30 ps plateau, holding the same targets through deselection.
* At deselection set both targets to 1 V with all word lines off for at least 114 ps. Then allow 82 ps for each later setup. Choose any next row, column and data value.
* Use the initial rail and line boxes of the finite-driver proof. The current state can start anywhere in the cap. The deadlines exclude the fall and subsequent recharge. The storage conclusions of the [voltage theorem](PROOF.md) apply unchanged.

## Current memory

Let J = 2.3, g = 460, δ = J/g = 0.005. The command a = clip(g(v−b),−J,J) drives a current p into the line. Use τp′ = a−p if τ > 0, and p = a otherwise. A positive-τ state is continuous through every switch. Add its ordinary differential equation to the charge-coordinate inclusion. It is locally bounded and continuous in state on each command interval. The exponential solution keeps |p| ≤ J. Integrating on any interval [s,t],

    ∫ p = ∫ a + τ(p(s)−p(t)).

In either sign add at most 2Jτ ≤ 4.968 fC to the endpoint cost B in the finite-driver proof. Pay this **once per comparison interval**, including intervals across a command change. The bounded current state is never reset. The command need only saturate in the required direction on the interval in question. No assumption is made about the sign of the delivered current at its beginning.

## Guard and setup

Write W = 0.05−δ = 0.045. From the initial 3 mV allowance, reaching an outer guard boundary first requires at least W of motion against a saturated command. The same is true starting at any visit to the central band of radius δ about the target. Use the high port for the high line. For the low line use the free port for an upper exit at 1.05 during setup, then the low port for a return to 0.10 after first reaching 0.05+δ, or a descent to zero. During recharge an upper crossing at 1.05 is still opposed above 1+δ. A descent below 0.05−δ would still have a command of +J there, even across the target switch. Use the closed-prefix argument of the finite-driver proof, with the following margins after including lag.

| Selected port | Remaining rate in mA | C− W − B − 4.968 in fC, rounded down |
|---|---:|---:|
| free | 1.738963 | 0.227892 |
| high | 0.170555 | 0.718704 |
| low | 0.484622 | 0.494659 |
| both high | 0.050325 | 0.715524 |

Opposition to discharge gives R⁻ = 2.284867 mA. The test T R⁻ > C+ (b₀−0.05−δ) + B + 4.968 with the free port passes for (T,b₀) = (78,1.003) and (82,1.05), with at least 1.235026 and 1.901859 fC respectively. Here b₀ is an upper bound. These numbers and the return tests are [exact fraction calculations](lag.py).

## Reuse without resetting the current

A line in the written pair visits [1−δ,1+δ] by 114 ps of recharge. Otherwise 114 R ≤ C+ (1−δ)+B+4.968 on the free port, contradicted by a margin over 12.784547 fC. After any visit it stays inside the 50 mV guard by the free-port excursion test. In fact there is a visit **between 65 and 114 ps**. If the only visits were earlier, at 65 ps the error would be at most 50 mV and there would be 49 ps continuously on one saturated side. This would require 49 R ≤ C+ W+B+4.968, false by over 71 fC.

For each other column the both-high port proves the guard throughout, including the off period. From 65 ps all cells on every column are in the idle set, as the 6 ps and 55 ps storage transfers fit within that time. During the next 49 ps the free port covers the designated off drain on any column. Its source range covers the idle set. Missing the central band for those 49 ps would require the same impossible inequality with distance W. Thus each line on every column has a late visit.

To prove the guard for the next operation, designate its row already at 65 ps of recharge. For each line take a late visit as the start of the next excursion comparison. The other 63 rows meet their idle bounds throughout that comparison. On a column about to be half-selected, the designated cell enters the both-high set directly from idle. This designation for an estimate changes no physical state. If recharge continues, the same argument applies across the extra idle time. A subsequent high target stays at 1 V. For a new low target the upper exit at 1.05 is opposed by −J above 1+δ under **both** commands. The free-port comparison starting at the late visit runs only until setup is complete. All other low-band comparisons begin on their own threshold crossings. This avoids paying two transient costs on a single excursion.

[Lag.lean](Lag.lean) checks the four guard margins and four time comparisons. The lag equation, late visits and their composition are on paper. No assertion is made for a two-tap network, a 2 ps lag, a shared current cap or an implementation with an additional transport delay.
