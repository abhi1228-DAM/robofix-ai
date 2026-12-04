#!/usr/bin/env python3
"""Build persistent Streamlit iframe assets from RoboFix's source HTML."""
from __future__ import annotations

import ast
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENTS = ROOT / "components" / "robofix_visuals"


def assigned_string(path: Path, name: str) -> str:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name
            for target in node.targets
        ):
            value = ast.literal_eval(node.value)
            if not isinstance(value, str):
                raise TypeError(f"{name} must be a string")
            return value
    raise RuntimeError(f"Could not find {name} in {path}")


def main() -> None:
    scene = assigned_string(ROOT / "robofix_3d_scene.py", "SCENE_HTML")
    map_html = assigned_string(ROOT / "mapping_display.py", "MAP_HTML")

    scene_anchor = "  const THREE = await import('three');"
    if scene.count(scene_anchor) != 1:
        raise RuntimeError("Expected exactly one Three.js bootstrap anchor")
    scene = scene.replace(
        scene_anchor,
        "  let LIVE_ODOMETRY = {};\n" + scene_anchor,
        1,
    )
    old_init = "  window.updateRoboFixSnapshot(LIVE_ODOMETRY);"
    new_init = (
        "  const pendingSnapshot = window.__ROBOFIX_PENDING_SNAPSHOT__;\n"
        "  window.updateRoboFixSnapshot(pendingSnapshot || LIVE_ODOMETRY);\n"
        "  window.__ROBOFIX_PENDING_SNAPSHOT__ = null;"
    )
    if scene.count(old_init) != 1:
        raise RuntimeError("Expected exactly one persistent scene update hook")
    scene = scene.replace(old_init, new_init, 1)

    scene_index = scene.replace(
        "</body>",
        '<script type="module" src="./component.js"></script>\n</body>',
    )
    map_index = map_html.replace(
        "</body>",
        '<script type="module" src="./component.js"></script>\n</body>',
    )
    (COMPONENTS / "robofix_scene").mkdir(parents=True, exist_ok=True)
    (COMPONENTS / "robofix_map").mkdir(parents=True, exist_ok=True)
    (COMPONENTS / "robofix_scene" / "index.html").write_text(
        scene_index, encoding="utf-8"
    )
    (COMPONENTS / "robofix_map" / "index.html").write_text(
        map_index, encoding="utf-8"
    )
    subprocess.run(
        ["npm", "run", "build"],
        cwd=COMPONENTS,
        check=True,
    )
    print("Generated persistent RoboFix 3D scene and SLAM map components.")


if __name__ == "__main__":
    main()
