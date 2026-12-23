# Low preset targets

30 FPS cap, 33.3 ms frame budget, simple collisions, shared materials, one directional light and no dynamic shadows. Target initial APK under 100 MB and final under 300 MB.

On Galaxy M02s with 3 GB RAM, collect CPU and GPU frame times and memory after ten minutes of continuous movement. Compare median and 95th percentile frame times, peak memory and thermal slowdown. Repeat with five bots before scaling. No measured device results yet.

The fort embellishments share one static mesh surface. Each warrior outfit uses one additional surface, with mobile parts such as the weapon kept independent. Check startup mesh construction time on low-end devices before adding further detail.

## Early scaling check

Run godot --headless --fixed-fps 60 --script tests/profile.gd in the editor build. The shipping game always starts with five rivals. AI target scans occur about every 170 ms locally and 550 ms past 15 metres. A single seeded 900-tick desktop simulation, excluding the first 60 ticks, yielded these wall-clock intervals. Counts fell as rivals fought.

| Starting / final bots | Median microseconds | p95 microseconds | Godot static MB |
|---|---:|---:|---:|
| 5 / 4 | 546 | 703 | 53.5 |
| 8 / 6 | 616 | 874 | 53.9 |
| 10 / 8 | 664 | 791 | 54.3 |

No graphics work, phone thermals or Android process memory were measured here. Repeat on target hardware before increasing match size. Ultra Low requests 60% 3D scale and 30 FPS cap, Low 75% and 30, Medium 90% and 45, High 100% and 60. Actual scale support, refresh limits and frame rates require device verification.

## 0.6.0-dev candidate

The new rig has independent elbow, shoulder, hip and knee joints. Pool capacity is twelve arrows. A single seeded 900-tick desktop probe on the first candidate measured median / p95 intervals of 622 / 729 microseconds for five starting rivals, 676 / 824 for eight, and 734 / 918 for ten. Final counts were four, five and seven. These are headless engine intervals before the final scenery batch. They exclude graphics and do not establish handset capacity.

The initial staged Linux llvmpipe village capture submitted 205 visible draws and 41,192 primitives. Static box groups now use one MultiMesh per repeated tint. The three generated 128-square RGB tiles together need about 192 KiB of pixel data including mip levels before driver padding. CI reports final visible submissions plus source geometry counts in lines starting BUDGET. The mesh walk counts original boxes once, since the instanced replacements retain the originals as hidden physics parents. Model and scene triangle totals include attached weapons and hidden parts. The 12-frame intervals are capped software-renderer observations from a staged camera with match updates frozen. They are not gameplay FPS.
