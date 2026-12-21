# tgd3d: Direct3D 9/10/11 on Vulkan (NVK) without DXVK

A snapshot of `src/nouveau/tgd3d` from
[ruje0504-2/mesa-switch-woa](https://github.com/ruje0504-2/mesa-switch-woa)
(branch `tgd3d-vulkan`, commit `6ce029364e04eefb5ca47e0605229b841d9a1888`, 2026-12-20),
the code behind ruje's statement that the project is "abandoning dxvk to directly use tgd3d
to run dx9-11 games" ([GBAtemp post #9](https://gbatemp.net/threads/mesa-switch-woa-native-gpu-drivers-for-windows-11-on-nintendo-switch.686424/post-10958430)).
Everything is MIT; see `LICENSE.MIT.txt` and the per-file SPDX lines. The code is ruje's.

## What it is

A WDDM user-mode driver (`TegraGpuD3DVk.dll`). The Direct3D runtime calls its DDI directly and
it records Vulkan commands for the NVK ICD installed beside it, so no application-side
`d3d9.dll`/`d3d11.dll`/`dxgi.dll` replacement is involved:

    D3D runtime -> tgd3d (WDDM UMD DDI) -> Vulkan -> NVK -> GM20B

| Area | Files in `src/` |
|---|---|
| Entry points, adapter/device, DXGI | `tgd3d_entry.cpp`, `tgd3d_device.cpp`, `tgd3d_dxgi.cpp`, `tgd3d_offer.cpp` |
| Direct3D 10/11 DDI | `tgd3d_ddi11.cpp`, `tgd3d_state.cpp`, `tgd3d_draw.cpp`, `tgd3d_resource.cpp`, `tgd3d_blit.cpp`, `tgd3d_clear.cpp`, `tgd3d_compute.cpp`, `tgd3d_query.cpp`, `tgd3d_sampler.h`, `tgd3d_format.cpp` |
| Direct3D 9 DDI (`legacy9`) | `tgd3d_legacy9*.cpp/.h`: device, fixed-function pipeline, SM1-3 shaders, textures, blend, depth, clip, point/line, multisample, formats |
| Shader front end | `tgd3d_shader.cpp`, `tgd3d_shader_cache.cpp`, `tgd3d_shader_shortcut.h`; DXBC/SM3 to SPIR-V through [dxbc-spirv](https://github.com/doitsujin/dxbc-spirv) (MIT, `src/third_party/dxbc-spirv.LICENSE`) |
| Vulkan, submission, pacing | `tgd3d_vk.cpp/.h`, `tgd3d_cmd.cpp`, `tgd3d_runtime*.cpp`, `tgd3d_upload.cpp`, `tgd3d_frame_pacing.h` |
| Video (DXVA H.264 to NVDEC) | `tgd3d_video.cpp`, `tgd3d_dxva_h264.h`, `tgd3d_h264_map.*`, `tgd3d_csc.*`, `shaders/nv12.*` |
| Tracing (ETW) | `tgd3d_trace.cpp/.h` |
| Build | `meson.build`, `tgd3d.def` |

`subprojects/` has the dxbc-spirv wrap and the four SM3 patches it needs
(`legacy-points`, `missing-color0`, `predicate-flow`, `semantic-components`).

## The rest of the tree it needs (`mesa/`)

tgd3d only builds and runs inside mesa-switch-woa, so the pieces it depends on are here too, as
a snapshot of the same commit:

- `mesa/new/`: files that exist only in the fork. The NVK Windows backend
  (`src/nouveau/vulkan/nvkmd/windows`, with `build_icd.py`), `nvdec`, `nvk_tgd3d_state.*`, the Win32
  disk cache and WSI headers, and the whole WDDM kernel driver and its build scripts
  (`tegra-x1-wddm/{core,platform,windows,tools,tests,integration}`). The 37 MB of `tegra-x1-wddm/docs`
  are left upstream.
- `mesa/mesa-switch-to-woa.patch`: the fork's edits to 78 files it inherited from
  [danfromtico/mesa-switch](https://github.com/danfromtico/mesa-switch) at `0ff52079` (NVK, the Vulkan
  runtime and WSI, `meson.build`/`meson.options`). Zink, d3d10umd, docs and CI files are left out.

`overlay.py MESA_SRC --apply-patch` turns a plain mesa-switch checkout at `0ff52079` into the
fork's tree; without `--apply-patch` it works on a mesa-switch-woa checkout. Checked: from a clean
`0ff52079` checkout it writes 602 files, applies the patch, and every tracked file of the vendored
areas then compares byte for byte with upstream `6ce02936`; `--check` afterwards reports 0 differences.

The `tests` directories are included on purpose: `build_tgd3d.py` configures with `-Dbuild-tests=true` and builds
`tgd3d-contracts.exe` and the other test executables, and the `meson.build` files of `src/util`, `src/vulkan/wsi`
and `src/nouveau/tgd3d` list their files, so leaving them out breaks the Meson configure step.

Not included: NVIDIA's firmware (not redistributable), `tegra-x1-wddm/docs`, and the Zink/d3d10umd path
(only the one d3d10umd test source that tgd3d's tests list, `nvk_runtime.cpp`).

Licenses: tgd3d, the NVK/Mesa parts and the Windows ICD keep Mesa's MIT terms. Parts of the KMD are
GPL-2.0-only (T214 power code, the KMDF probe, the SwitchFan board code), and `core/gm20b_mmu.c` carries
Red Hat's nouveau notice. They are in `mesa/new/tegra-x1-wddm/{LICENSE.md,LICENSES,NOTICE}` and the
per-file SPDX lines; this repository is GPL-2.0 (`LICENSE`).

## Use

    # 1. check out mesa-switch-woa (tgd3d-vulkan), or a plain mesa-switch at 0ff52079, then
    drivers/tgd3d/overlay.py /path/to/checkout [--apply-patch]    # --check only compares
    # 2. build with the author's scripts, as drivers/nvk/build_desktop.sh does
    python3 tegra-x1-wddm/tools/build_tgd3d.py --out OUT --cross-file drivers/nvk/windows-arm64.ini \
        --sdk-include SDK_INC --wdk-include WDK_INC          # add --cpu-sync-control for the CPU-sync mode

`build.py` of the KMD checks with git that `0ff52079` is an ancestor of the checkout's HEAD, so use a
real git checkout of mesa-switch, not an exported tree.

## Status

Experimental. The snapshot was copied byte for byte (see the check above). It has **not** been built or run here: the Windows ARM64 build
needs the WDK/SDK and the result needs a console. The README of the upstream directory
(`src/nouveau/tgd3d/README.md`, in Chinese) lists the open items; among them the WDDM 2.0 UMD / DXGI
1.4 MPO path fails native acceptance, and the cold-start hang is still open. Upstream describes this as
neither full D3D10 conformance nor a drop-in DXVK replacement for every game. ruje's forum post is
a direction, and does not say that DXVK has been removed from any build.
