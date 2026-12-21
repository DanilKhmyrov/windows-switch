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

## What is not here

- The unit/contract tests (`src/nouveau/tgd3d/tests`, 1.8 MB) stay upstream.
- The sources include headers from the rest of mesa-switch-woa (`nouveau/vulkan/nvkmd/windows`,
  `nouveau/nvdec`, `util`, `tegra-x1-wddm/windows/nvdec_control.h`) and need the matching NVK ICD
  and KMD. They cannot be built from this directory alone.

## Use

    # 1. check out mesa-switch-woa (tgd3d-vulkan) and put this snapshot over it
    drivers/tgd3d/overlay.py /path/to/mesa-switch-woa            # --check only compares
    # 2. build with the author's script, as drivers/nvk/build_desktop.sh does
    python3 tegra-x1-wddm/tools/build_tgd3d.py --out OUT --cross-file drivers/nvk/windows-arm64.ini \
        --sdk-include SDK_INC --wdk-include WDK_INC          # add --cpu-sync-control for the CPU-sync mode

`drivers/nvk/build_desktop.sh` already builds this UMD from a checkout, so after the overlay it
builds the snapshot unchanged.

## Status

Experimental. This snapshot was copied byte for byte and `overlay.py --check` reports no difference
against upstream at the commit above. It has **not** been built or run here: the Windows ARM64 build
needs the WDK/SDK and the result needs a console. The README of the upstream directory
(`src/nouveau/tgd3d/README.md`, in Chinese) lists the open items; among them the WDDM 2.0 UMD / DXGI
1.4 MPO path fails native acceptance, and the cold-start hang is still open. Upstream describes this as
neither full D3D10 conformance nor a drop-in DXVK replacement for every game. ruje's forum post is
a direction, and does not say that DXVK has been removed from any build.
