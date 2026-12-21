#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Overlay the vendored tgd3d sources onto a mesa-switch-woa checkout.

tgd3d is the author's (ruje0504-2) Direct3D 9/10/11 user-mode driver that talks to
Vulkan (NVK) directly, without DXVK.  Its sources include headers from the rest of
the mesa-switch-woa tree (nouveau/vulkan/nvkmd/windows, nvdec, util, tegra-x1-wddm),
so it still has to be built inside that tree.  This script copies our snapshot over
src/nouveau/tgd3d and the dxbc-spirv wrap, then reports what changed.  With --apply-patch it
also brings a plain danfromtico/mesa-switch checkout (0ff52079) up to mesa-switch-woa: the
patch carries the edits to existing files, mesa/new/ the files that only exist in the fork.

    drivers/tgd3d/overlay.py MESA_SRC [--check] [--apply-patch]

--check changes nothing; it exits 1 when the checkout differs from the snapshot.
"""
import argparse
import filecmp
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# (snapshot directory, destination relative to the mesa-switch-woa root)
MAPPINGS = (
    (HERE / "src", Path("src/nouveau/tgd3d")),
    (HERE / "subprojects", Path("subprojects")),
    # files that exist only in mesa-switch-woa (NVK Windows backend, KMD, nvdec, ...)
    (HERE / "mesa" / "new", Path(".")),
)
# mesa-switch-woa's edits to existing mesa-switch files, as one patch against PATCH_BASE.
PATCH = HERE / "mesa" / "mesa-switch-to-woa.patch"
PATCH_BASE = "0ff52079ca9e9e837ed27eb95a8d239f439a1864"
# Files the build needs from the rest of the tree; a missing one means a wrong checkout.
REQUIRED = (
    "meson.build",
    "src/nouveau/vulkan/nvk_device.c",
    "src/vulkan/runtime/vk_graphics_state.c",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesa", type=Path, help="mesa-switch-woa checkout")
    parser.add_argument("--check", action="store_true", help="report differences only")
    parser.add_argument("--apply-patch", action="store_true",
                        help="first apply mesa/mesa-switch-to-woa.patch (for a plain danfromtico/mesa-switch "
                             f"checkout at {PATCH_BASE[:8]}); skipped when it is already applied")
    args = parser.parse_args()
    root = args.mesa.resolve()
    missing = [r for r in REQUIRED if not (root / r).is_file()]
    if missing:
        sys.exit("not a mesa-switch-woa tgd3d checkout, missing: " + ", ".join(missing))
    if args.apply_patch:
        git = ["git", "-C", str(root), "apply"]
        if subprocess.run(git + ["--check", "-R", str(PATCH)], capture_output=True).returncode == 0:
            print("patch already applied")
        elif args.check:
            sys.exit("mesa-switch-to-woa.patch is not applied; run without --check")
        else:
            subprocess.run(git + [str(PATCH)], check=True)
            print("applied mesa-switch-to-woa.patch")
    changed = []
    for source, dest in MAPPINGS:
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            target = root / dest / path.relative_to(source)
            if target.is_file() and filecmp.cmp(path, target, shallow=False):
                continue
            changed.append(target.relative_to(root))
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
    for c in changed:
        print(("differs: " if args.check else "wrote:   ") + c.as_posix())
    print(f"{len(changed)} file(s) {'differ' if args.check else 'written'}")
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    sys.exit(main())
