"""ST1: python -m stretch.cluster_bootstrap từ thư mục gốc của lab."""
from pathlib import Path

import numpy as np

from lib import sim
from lib.io import load_pack
from starter.diagnosis import scene_cluster_bootstrap_ci


def compare(success, ids, n_boot=5000, seed=13):
    """Cùng dữ liệu, cùng số mẫu lặp, thay đổi đơn vị lấy mẫu."""
    rng = np.random.default_rng(seed)
    rates = rng.choice(success, size=(n_boot, len(success)), replace=True).mean(axis=1)
    episode = np.percentile(rates, [2.5, 97.5])
    scene = scene_cluster_bootstrap_ci(success, ids, n_boot=n_boot, seed=seed)
    return episode, scene


def main():
    data = load_pack(Path("data/my_data")).scenarios
    ids = data["cluster_id"]
    groups, sizes = np.unique(ids, return_counts=True)
    if len(ids) != 60 or len(groups) != 15 or not np.all(sizes == 4):
        raise ValueError("ST1 cần 15 cụm, mỗi cụm 4 lượt.")
    fields = ("v_init", "t_cut", "gap_cut", "v_lead", "gap_rear")
    for name, planner, det in [
        ("v1", "SafeRule", "v1"),
        ("v2_monolith", "PercMLP", "v2"),
        ("v2_staged_patch", "PercMLP_plus", "v2_patched"),
    ]:
        success = np.array([
            sim.run_episode(
                planner, {key: float(data[key][i]) for key in fields},
                follower_mode="reactive",
                det_detect_delay_s=float(data[det + "_delay"][i]),
                det_missed=bool(data[det + "_missed"][i]),
            )["success"]
            for i in range(len(ids))
        ])
        print(name, f"{success.sum()}/{len(ids)}")
        for label, (lo, hi) in zip(("episode", "scene"), compare(success, ids)):
            print(f"  {label}: [{lo:.2%}, {hi:.2%}] width={100*(hi-lo):.2f} pp")


if __name__ == "__main__":
    main()
