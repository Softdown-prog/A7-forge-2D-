"""Verify the baked Python driver can use the already present browser files."""
import importlib.resources
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"])
assert root.is_absolute()
registry = importlib.resources.files("playwright").joinpath(
    "driver", "package", "browsers.json"
)
browsers = {item["name"]: item for item in json.loads(registry.read_text())["browsers"]}
for name in ("chromium", "chromium-headless-shell"):
    assert browsers[name]["revision"] == "1194", f"Incompatible driver revision: {name}"
    assert browsers[name]["browserVersion"] == "141.0.7390.37"
full = root / "chromium-1194/chrome-linux/chrome"
headless = root / "chromium_headless_shell-1194/chrome-linux/headless_shell"
for executable in (full, headless):
    assert executable.is_file() and os.access(executable, os.X_OK), (
        f"Existing base does not provide required executable: {executable}"
    )
with sync_playwright() as playwright:
    assert Path(playwright.chromium.executable_path) == full
print("Existing browser and headless shell verified: Chromium 141.0.7390.37 / r1194")
