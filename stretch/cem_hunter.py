"""ST2: python -m stretch.cem_hunter. Tổng cộng 120 lượt mô phỏng."""
from dataclasses import dataclass
from itertools import product

import numpy as np

from lib import sim
from starter.scenarios import min_ttc


# Miền vận tốc và khoảng hở trong data/generate.py, mở rộng trễ theo ST2.
LOW = np.array([1.55, 1.85, 0.0])
HIGH = np.array([1.95, 3.35, 0.8])


@dataclass
class Trial:
    point: np.ndarray
    crash: bool
    ttc: float
    impact_speed: float
    min_gap: float

    @property
    def failure(self):
        return self.crash or self.ttc < 0.4

    @property
    def risk(self):
        # Khi TTC cùng bằng 0, ưu tiên va chạm có tốc độ áp sát cao hơn.
        return (self.crash, -self.ttc, self.impact_speed)


def evaluate(point):
    speed, gap, delay = map(float, point)
    ep = sim.run_episode(
        "PercMLP_plus", dict(v_init=speed, gap_cut=gap, t_cut=2.0, v_lead=0.05),
        follower_mode="reactive", extra_delay_s=delay,
    )
    ego, lead = ep["ego_speeds"], ep["lead_speeds"]
    ttc = min_ttc(ep["gaps_m"], ego, lead)
    impact = float(ego[-1] - lead[-1]) if ep["front_collision"] else 0.0
    return Trial(point, bool(ep["collided"]), ttc, impact, float(np.min(ep["gaps_m"])))


def cem(rng, tolerance, budget=15):
    """CEM theo lô, dùng quãng áp sát của nhóm ưu tú để dự báo biên."""
    trials = [evaluate(p) for p in rng.uniform(LOW, HIGH, size=(4, 3))]
    while len(trials) < budget:
        elite = sorted(trials, key=lambda t: t.risk, reverse=True)[:2]
        selected = np.array([t.point for t in elite])
        mu = selected.mean(axis=0)
        sigma = np.maximum(selected.std(axis=0), 0.05 * (HIGH - LOW))
        # Lấy mẫu vận tốc và trễ từ phân phối mới, giữ chung cho cả cặp.
        point = rng.normal(mu, sigma)
        while np.any(point < LOW) or np.any(point > HIGH):
            point = rng.normal(mu, sigma)
        # Ước lượng nghiệm min_gap = 0 bằng dây cung khi hai mẫu có trễ gần nhau.
        # Nếu độ dốc không ổn định, dùng quãng áp sát trung bình.
        dg = selected[1, 1] - selected[0, 1]
        slope = (elite[1].min_gap - elite[0].min_gap) / dg if abs(dg) > 1e-6 else 0
        if abs(selected[1, 2] - selected[0, 2]) > 0.05 or not 0.1 <= slope <= 1.0:
            slope = 1.0
        center = mu[1] - np.mean([t.min_gap for t in elite]) / slope
        center += (point[2] - mu[2]) * (point[0] - 0.05)
        left = np.clip(center - tolerance / 2, LOW[1], HIGH[1] - tolerance)
        for gap in (left, left + tolerance):
            if len(trials) == budget:
                break
            trials.append(evaluate(np.array([point[0], gap, point[2]])))
        bracket = boundary(trials, tolerance)
        if bracket:
            _, lo, hi = bracket
            while len(trials) < budget:
                mid = evaluate((lo.point + hi.point) / 2)
                trials.append(mid)
                if mid.crash:
                    lo = mid
                else:
                    hi = mid
            break
    return trials


def boundary(rows, tolerance):
    """Lượt đầu có hai đầu mút trái trạng thái trên cùng lát (v, trễ)."""
    slices = {}
    for i, trial in enumerate(rows, 1):
        v, gap, delay = trial.point
        previous = slices.setdefault((v, delay), [])
        for other in previous:
            if trial.crash == other.crash:
                continue
            left, right = (trial, other) if trial.crash else (other, trial)
            width = right.point[1] - left.point[1]
            if 0 < width <= tolerance + 1e-12:
                return i, left, right
        previous.append(trial)
    return None


def main():
    rng_cem, rng_mc, rng_grid = [np.random.default_rng(s) for s in np.random.SeedSequence(28).spawn(3)]
    axes = [np.linspace(a, b, n) for a, b, n in zip(LOW, HIGH, (2, 15, 3))]
    tolerance = axes[1][1] - axes[1][0]
    grid = np.array(list(product(*axes)))
    adaptive = cem(rng_cem, tolerance)

    results = {
        "CEM": adaptive,
        "Monte Carlo": [evaluate(p) for p in rng_mc.uniform(LOW, HIGH, size=(15, 3))],
        "Grid": [evaluate(p) for p in rng_grid.permutation(grid)],
    }
    total = sum(map(len, results.values()))
    assert total == 120
    print("Calls:", total, "tolerance (m):", tolerance)
    for label, rows in results.items():
        print(label, len(rows), "calls,", sum(t.failure for t in rows), "failures,",
              sum(t.crash for t in rows), "crashes")
        print("  first failure:", next((i for i, t in enumerate(rows, 1) if t.failure), None))
        print("  first bracket:", boundary(rows, tolerance))
        print("  worst:", max(rows, key=lambda t: t.risk))
    early = boundary(adaptive, tolerance)
    reference = boundary(results["Grid"], tolerance)
    if early:
        first, lo, hi = early
        final_width = (hi.point[1] - lo.point[1]) / 2**(len(adaptive) - first)
        print("Final CEM bracket:", boundary(adaptive, final_width))
    if early and reference:
        print("Grid / CEM calls to first bracket:", reference[0] / early[0])
        # Kiểm tra ảnh hưởng của thứ tự duyệt, chỉ dùng lại 90 kết quả có sẵn.
        costs = []
        for _ in range(1000):
            order = rng_grid.permutation(len(grid))
            rows = [results["Grid"][i] for i in order]
            costs.append(boundary(rows, tolerance)[0])
        print("Grid calls p10/median/p90:", np.percentile(costs, [10, 50, 90]))
        print("Grid orders with >=5x:", sum(n >= 5 * first for n in costs), "/ 1000")
    for delay in axes[2]:
        row = [t for t in results["Grid"] if t.point[2] == delay]
        print("delay", delay, "crashes", sum(t.crash for t in row), "/", len(row))


if __name__ == "__main__":
    main()
