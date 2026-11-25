import os
import yaml
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
HOST_VARS_DIR = BASE_DIR / "inventory" / "host_vars"

def host_vars_path(pe_router):
    return HOST_VARS_DIR / f"{pe_router}.yaml"

def save_host_vars(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    with open(temp_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)
    os.replace(temp_path, path)

def restore_host_vars(path, original_text):
    if original_text is None:
        path.unlink(missing_ok=True)
    else:
        path.write_text(original_text, encoding="utf-8")
