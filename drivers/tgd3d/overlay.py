#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Overlay the vendored tgd3d sources onto a mesa-switch-woa checkout.

tgd3d is the author's (ruje0504-2) Direct3D 9/10/11 user-mode driver that talks to
Vulkan (NVK) directly, without DXVK.  Its sources include headers from the rest of
the mesa-switch-woa tree (nouveau/vulkan/nvkmd/windows, nvdec, util, tegra-x1-wddm),
so it still has to be built inside that tree.  This script copies our snapshot over
src/nouveau/tgd3d and the dxbc-spirv wrap, then reports what changed.

    drivers/tgd3d/overlay.py MESA_SRC [--check]

--check changes nothing; it exits 1 when the checkout differs from the snapshot.
"""
import argparse
import filecmp
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# (snapshot directory, destination relative to the mesa-switch-woa root)
MAPPINGS = (
    (HERE / "src", Path("src/nouveau/tgd3d")),
    (HERE / "subprojects", Path("subprojects")),
)
# Files the build needs from the rest of the tree; a missing one means a wrong checkout.
REQUIRED = (
    "src/nouveau/nvdec/nvdec.h",
    "src/nouveau/vulkan/nvkmd/windows/adapter_abi.h",
    "src/nouveau/vulkan/nvkmd/windows/nvdec_native.c",
    "tegra-x1-wddm/windows/nvdec_control.h",
    "tegra-x1-wddm/tools/build_tgd3d.py",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesa", type=Path, help="mesa-switch-woa checkout")
    parser.add_argument("--check", action="store_true", help="report differences only")
    args = parser.parse_args()
    root = args.mesa.resolve()
    missing = [r for r in REQUIRED if not (root / r).is_file()]
    if missing:
        sys.exit("not a mesa-switch-woa tgd3d checkout, missing: " + ", ".join(missing))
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
