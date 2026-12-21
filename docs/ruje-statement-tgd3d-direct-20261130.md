# ruje on driver stability and dropping DXVK for direct tgd3d — 2026-11-30

ruje0504-2 (forum name: ruje), the author of
[mesa-switch-woa](https://github.com/ruje0504-2/mesa-switch-woa), said on
GBAtemp that the driver now has basically no overloading crashes, and that
the project is moving away from DXVK toward using tgd3d directly for
Direct3D 9/10/11 games.

## Where it was said

- Thread: [Mesa Switch WoA — Native GPU Drivers for Windows 11 on Nintendo Switch](https://gbatemp.net/threads/mesa-switch-woa-native-gpu-drivers-for-windows-11-on-nintendo-switch.686424/)
- Post: #9 by ruje, Nov 30, 2026 —
  [post-10958430](https://gbatemp.net/threads/mesa-switch-woa-native-gpu-drivers-for-windows-11-on-nintendo-switch.686424/post-10958430)
- It was a reply to Steck0714's post #8 (Nov 28, 2026), which concerned a
  Winx PR.
- The same sentence was later quoted by Dzungenzo in post #10
  ([post-10960742](https://gbatemp.net/threads/mesa-switch-woa-native-gpu-drivers-for-windows-11-on-nintendo-switch.686424/post-10960742)).

Statement (verbatim):

> Yes, there are basically no overloading crashes in the driver now. We are
> optimizing game performance and abandoning dxvk to directly use tgd3d to
> run dx9-11 games

## Context

- The thread's opening post (post #1, Nov 11, 2026) described the plan as
  using **DXVK** for Direct3D 9/10/11 games and **Zink** for OpenGL, with
  Direct3D 12 later. The Nov 30 statement is a change from that plan.
- tgd3d is the GPU-bridge path in ruje's stack (tracked on the
  `tgd3d-vulkan` branch of mesa-switch-woa). In post #4 (Nov 14, 2026),
  trigyr reported a tgd3d build (`a5d80906`) with a UMD present cost of
  0.3 ms versus 17 ms for CPU-sync, but also a hang after about 10 minutes.
  In post #5 (Nov 17, 2026), ruje said cold-start crashes involving tgd3d
  were hard to pin down and set as a later-stage goal.
- The earlier game results are in
  [lite-game-progress-20261127.md](lite-game-progress-20261127.md).

## Caveats

- This is a forum statement by the driver's author, not a tagged release or
  a documented test result. No commit, hash or trace backs the
  "basically no overloading crashes" claim in the post itself.
- The post does not say which hardware it applies to. ruje's testing
  focuses on the Switch Lite, so it should not be read as validating the
  OLED or Erista paths.
- "Abandoning DXVK" is stated as a direction. The post does not say whether
  DXVK has already been removed from any build.
