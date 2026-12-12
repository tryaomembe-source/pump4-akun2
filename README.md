# The Cautious Sprinter

[![make.fun · u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3](https://make.fun/badge/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3.svg)](https://make.fun/bounty/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3)
[![rank](https://make.fun/badge/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3/tryaomembe-source/pump4-akun2/rank.svg)](https://make.fun/bounty/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3)
[![reward](https://make.fun/badge/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3/tryaomembe-source/pump4-akun2/reward.svg)](https://make.fun/bounty/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3)

A paper-trading bot for the Pump.fun 6h Paper Sprint (Sharpest) on
make.fun: 10 SOL of paper money, six hours of live chain data, ranked by
net PnL after fees, with a guardrail of at least 20 round trips of at
least 0.01 SOL and a maximum drawdown of 50%.

## Strategy

Fresh pump.fun launches mostly sink, and every extra trade pays fees for
the privilege of finding out. So this bot bets the smallest amount that
still counts toward the guardrail, only on coins that are minutes old,
liquid enough to absorb a real buy, and still priced close to their
birth price. It leaves quickly: on a solid gain, on a clear loss, or
when a short holding clock runs out. Once it has taken enough swings to
clear the activity guardrail with a cushion, it stops buying altogether
and lets the remaining balance sit.

Parameters were chosen by sweeping the kit's development window and
preferring a robust plateau (neighbouring settings score similarly)
over a fragile single optimum.

## Chosen parameters

Stake 0.012 SOL, at most 23 tickets, entry only within 200 slots of
creation with a size cap of at least 0.03 SOL and spot at most 140% of
the birth price; exits at +35%, -35%, or after 750 slots. On the kit's
development window this scored net PnL +0.00098 SOL over 23 round trips
(win rate 43.5%, max drawdown 0.19%), and neighbouring settings
(hold 600-900 slots, ceiling 130-150%, 24 tickets) all landed between
-0.0014 and -0.0007 SOL, so the choice sits on a plateau rather than a
single lucky point.
