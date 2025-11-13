from __future__ import annotations

import argparse
import json
from pathlib import Path

from factories.object_factory import ObjectFactory


def print_step(title: str) -> None:
    print(f"\n=== {title} ===")


def print_message(msg) -> None:
    print(f"[event] {msg.message_type} -> {msg.payload}")


def run_simulation(semantic, schedule, simulation) -> None:
    print_step("执行推演")
    simulation.stream(print_message)
    simulation(semantic, schedule)
    simulation.run()
    print_step("推演快照")
    snap = simulation.snapshot()
    print(json.dumps(snap, ensure_ascii=False, indent=2))
    print_step("推演历史记录")
    for rec in simulation.history():
        print(f"- {rec['type']} -> {rec['payload']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="sample_config_rich.json")
    args = parser.parse_args()
    cfg_path = Path(args.config)
    print_step("加载配置文件")
    with cfg_path.open("r", encoding="utf-8") as f:
        cfg = json.load(f)
    factory = ObjectFactory(cfg)

    print_step("构建层级本体")
    semantic = factory.create_semantic(cfg.get("semantic", {}))         # 语义层
    schedule = factory.create_schedule(cfg.get("schedule", {}))         # 动作层
    simulation = factory.create_simulation(cfg.get("simulation", {}))   # 推演层

    semantic.visualize()
    schedule.visualize()
    simulation.visualize()

    run_simulation(semantic, schedule, simulation)


if __name__ == "__main__":
    main()
