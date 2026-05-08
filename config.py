import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

DEFAULT_CONFIG = {
    "generation_count": 0,
    "last_params": {
        "difficulty": "medium",
        "add_enabled": True,
        "sub_enabled": True,
        "mul_enabled": False,
        "add_min": 1,
        "add_max": 20,
        "add_carry": True,
        "sub_min": 1,
        "sub_max": 20,
        "sub_borrow": True,
        "mul_a_min": 1,
        "mul_a_max": 9,
        "mul_b_min": 1,
        "mul_b_max": 9,
        "total_count": 100,
    },
    "output_dir": os.path.expanduser("~/Desktop"),
}


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return dict(DEFAULT_CONFIG)


def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get_count():
    cfg = load_config()
    return cfg.get("generation_count", 0)


def increment_count():
    cfg = load_config()
    cfg["generation_count"] = cfg.get("generation_count", 0) + 1
    save_config(cfg)
    return cfg["generation_count"]


def save_last_params(params):
    cfg = load_config()
    cfg["last_params"] = params
    save_config(cfg)


def load_last_params():
    cfg = load_config()
    return cfg.get("last_params", dict(DEFAULT_CONFIG["last_params"]))


def get_output_dir():
    cfg = load_config()
    return cfg.get("output_dir", DEFAULT_CONFIG["output_dir"])


def save_output_dir(path):
    cfg = load_config()
    cfg["output_dir"] = path
    save_config(cfg)
