import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

DEFAULT_CONFIG = {
    "generation_count": 0,
    "output_dir": os.path.expanduser("~/Desktop"),
    "last_mode": "oral",
    "oral_params": {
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
    "vertical_params": {
        "difficulty": "digits3",
        "add_enabled": True,
        "sub_enabled": True,
        "min_digits": 3,
        "max_digits": 3,
        "add_carry": True,
        "sub_borrow": True,
        "total_count": 32,
    },
}


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        # Migrate old format
        if "last_params" in cfg and "oral_params" not in cfg:
            cfg["oral_params"] = cfg.pop("last_params")
            save_config(cfg)
        return cfg
    return dict(DEFAULT_CONFIG)


def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get_count():
    return load_config().get("generation_count", 0)


def increment_count():
    cfg = load_config()
    cfg["generation_count"] = cfg.get("generation_count", 0) + 1
    save_config(cfg)
    return cfg["generation_count"]


def get_output_dir():
    return load_config().get("output_dir", DEFAULT_CONFIG["output_dir"])


def save_output_dir(path):
    cfg = load_config()
    cfg["output_dir"] = path
    save_config(cfg)


# -- Oral params --

def save_oral_params(params):
    cfg = load_config()
    cfg["oral_params"] = params
    save_config(cfg)


def load_oral_params():
    cfg = load_config()
    return cfg.get("oral_params", dict(DEFAULT_CONFIG["oral_params"]))


# -- Vertical params --

def save_vertical_params(params):
    cfg = load_config()
    cfg["vertical_params"] = params
    save_config(cfg)


def load_vertical_params():
    cfg = load_config()
    return cfg.get("vertical_params", dict(DEFAULT_CONFIG["vertical_params"]))


# -- Last mode --

def save_last_mode(mode):
    cfg = load_config()
    cfg["last_mode"] = mode
    save_config(cfg)


def get_last_mode():
    return load_config().get("last_mode", DEFAULT_CONFIG["last_mode"])
