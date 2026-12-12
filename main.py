"""The Cautious Sprinter: many tiny tickets, none of them precious.

A fresh pump.fun coin is a lottery ticket that usually expires worthless,
and the house takes a fee on every ticket bought and sold. This bot
therefore buys the cheapest ticket that still counts toward the activity
guardrail, only while the coin is still young and priced close to where
it was born, and it cashes out fast: on a clear win, on a clear loss, or
when a short clock runs out. After enough tickets to clear the guardrail
with a cushion, it stops buying and simply guards what is left.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bot  # noqa: E402

LAMPORTS = makefun_bot.LAMPORTS_PER_SOL

# Ticket size and how many tickets in total. The stake sits just above
# the 0.01 SOL round-trip floor so every finished trade counts, and the
# ticket budget sits a few trades above the 20 round-trip guardrail so a
# couple of unfilled orders cannot sink the entry.
STAKE_MILLI_SOL = 12            # 0.012 SOL per ticket
MAX_TICKETS = 23

# A coin qualifies only while it is newborn, liquid enough to take a
# real buy, and still priced near its birth price: no chasing pumps.
MAX_AGE_SLOTS = 200
MIN_CAP_MILLI_SOL = 30          # size cap at least 0.03 SOL
CEILING_NUM, CEILING_DEN = 7, 5

# Exits: bank a strong move, cut a broken one, never overstay.
TARGET_PCT = 135                # sell at +35% over cost
FLOOR_PCT = 65                  # sell at -35% under cost
MAX_HOLD_SLOTS = 750
SLIPPAGE_BPS = 3000


class CautiousSprinter:
    """Remembers birth prices, open tickets and coins already tried."""

    def __init__(self):
        self.birth = {}
        self.bought_at = {}
        self.tried = set()
        self.tickets = 0

    @staticmethod
    def _reserves(curve):
        if curve is None or curve.virtual_token_reserves <= 0:
            return None
        return curve.virtual_quote_reserves, curve.virtual_token_reserves

    def _learn_births(self, state, batch):
        for event in batch["events"]:
            if event["event"] != "CreateEvent":
                continue
            mint = event["mint"]
            if mint not in self.birth:
                spot = self._reserves(state.curves.get(mint))
                if spot is not None:
                    self.birth[mint] = spot

    def _still_cheap(self, mint, curve):
        start = self.birth.get(mint)
        now = self._reserves(curve)
        if start is None or now is None:
            return False
        # now_q/now_t <= 5/4 * start_q/start_t, compared in integers.
        return now[0] * start[1] * CEILING_DEN <= CEILING_NUM * start[0] * now[1]

    def _sell_orders(self, state, allowance):
        selling = {p.order["mint"] for p in state.pending.values()
                   if p.order["side"] == "sell"}
        orders = []
        for mint, bag in state.positions.items():
            if len(orders) >= allowance:
                break
            if mint in selling or bag.cost_lamports <= 0:
                continue
            curve = state.curves.get(mint)
            spot = self._reserves(curve)
            if spot is None or curve.complete:
                continue
            # What the bag would fetch at spot, as value_num/value_den.
            value_num = bag.token_amount * spot[0]
            value_den = spot[1]
            cost = bag.cost_lamports
            won = value_num * 100 >= TARGET_PCT * cost * value_den
            lost = value_num * 100 <= FLOOR_PCT * cost * value_den
            stale = state.slot - self.bought_at.get(mint, state.slot) >= MAX_HOLD_SLOTS
            if won or lost or stale:
                orders.append({
                    "side": "sell",
                    "mint": mint,
                    "token_amount": bag.token_amount,
                    "max_slippage_bps": SLIPPAGE_BPS,
                })
        return orders

    def _buy_orders(self, state, batch, allowance):
        if allowance <= 0 or self.tickets >= MAX_TICKETS:
            return []
        caps = state.hello["caps"]
        slots_free = caps["max_open_positions"] - state.committed_position_count()
        cash = state.free_cash_lamports()
        fee = state.tx_fee_lamports()
        stake = STAKE_MILLI_SOL * LAMPORTS // 1000
        min_cap = MIN_CAP_MILLI_SOL * LAMPORTS // 1000
        orders = []
        candidates = []
        for event in batch["events"]:
            if event["mint"] not in candidates:
                candidates.append(event["mint"])
        for mint in candidates:
            if len(orders) >= allowance or slots_free <= 0 or self.tickets >= MAX_TICKETS:
                break
            if mint in self.tried or mint in state.positions:
                continue
            curve = state.curves.get(mint)
            if curve is None or curve.complete or curve.created_slot is None:
                continue
            if state.slot - curve.created_slot > MAX_AGE_SLOTS:
                continue
            if not self._still_cheap(mint, curve):
                continue
            if state.max_buy_lamports(mint) < min_cap:
                continue
            if cash < stake + fee:
                break
            orders.append({
                "side": "buy",
                "mint": mint,
                "quote_lamports": stake,
                "max_slippage_bps": SLIPPAGE_BPS,
            })
            self.tried.add(mint)
            self.bought_at[mint] = state.slot
            self.tickets += 1
            cash -= stake + fee
            slots_free -= 1
        return orders

    def on_batch(self, state, batch):
        self._learn_births(state, batch)
        allowance = state.hello["caps"]["max_orders_per_batch"]
        orders = self._sell_orders(state, allowance)
        orders += self._buy_orders(state, batch, allowance - len(orders))
        return orders


_bot = CautiousSprinter()

if __name__ == "__main__":
    makefun_bot.run(_bot.on_batch)
