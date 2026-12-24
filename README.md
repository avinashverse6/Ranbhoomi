# Ranbhoomi • The Nine Valleys

Unity 6000.3.22f1 Android source candidate 0.3.0. The earlier [relay](https://github.com/avinashverse6/Ranbhoomi/commit/f542037a463017334c17e7d09153b8868eb84090) and [fort](https://github.com/avinashverse6/Ranbhoomi/commit/91b668259cda412e3e07d9c84c82f78c521f2868) ran on the owner's Galaxy M02s. This expanded version still needs Unity compilation and a device test.

## Play

Pick a spawn by tapping its name in camp. Settings starts at 15 rivals, with 5 for lower load and an experimental 30. New installs default to 540p and 30 FPS. Existing preferences carry over. Higher caps appear only for compatible refresh multiples. The FPS meter is optional and local.

* Left drag to move. Right drag to look. Toggle Sprint, Aim or Crouch. Jump animates a leap without vaulting cover. Hold Strike or Fire to repeat. Ranged targeting assists by horizontal angle and visibility, with immediate damage and a cosmetic trail.
* Take the nearby bow or find supplies in town. Taking a third weapon drops the equipped one. Tap the weapon name or use Pack to switch. Rarity affects attack power. Armour, helmet and shield reduce damage passively. Carry up to three remedies. Healing takes 1.8 seconds.
* On the north-up map, white dots mark caches, cyan marks the safe centre and boundary, amber marks a custom destination. Tap the minimap and choose a spot. Follow the turn guidance. Rivers slow movement away from bridges. The zone starts closing at 45 seconds. Be the last guard alive.
* Desktop checks use WASD, mouse drag, Shift, Space, C, F, E, Q, H, M and Escape. Settings, match count, wins and best eliminations are device-local. In-progress rounds are not saved.

## One owner-controlled Android check

After confirming sufficient free minutes in [Unity Cloud](https://cloud.unity.com/), reuse the existing manual target on feasibility/unity-armv7. Verify the intended commit, keep incremental cache and existing signing, and start one build only. Do not enable automatic triggers or billing. Stop at a payment or upgrade request. Check RAN_RELAY_APK in the build log. The unchanged guard requires ARMv7 IL2CPP, GLES3 and an offline manifest screen. Target SDK 35, minimum 25, package org.avinashverse.ranrelay. ARM64 would need separate guard and device verification. A different debug key may block upgrade. Uninstalling erases local preferences and statistics.

Install the resulting APK from your private build history. Test in airplane mode at 540p/30 with the FPS meter. Check camp, loading, three simultaneous touches, pickup, swap, combat, zone, map markers, pause/resume, death and restart. Cross a bridge and a tile boundary. Record APK bytes, frame drops and thermal behaviour over three matches. A profiler or Android memory report is needed to assess peak RAM. The goals are under 1 GB each for APK and peak runtime RAM. No padding was added to reach 300–500 MB.

## Reproduce checks from the repository root

~~~sh
python3 Tests/SourceCheck.py
dotnet run --project Tests/Check.csproj
dotnet run --project Tests/Host/Host.csproj
blender -b -P Tools/GuardPreview.py
blender -b -P Tools/FortPreview.py
~~~

Use .NET 8 and Blender 4.3. The host harness runs the actual Courtyard methods with fake Unity device, timing, transform and draw APIs. Its temporary triangle dump feeds the fort preview. Both previews go into Builds. They use Blender lighting and simplified materials. Neither is a Unity screenshot. The host tests cannot validate Unity API availability, importing, shaders, actual skinning, touch latency, signing or Android performance.

## Scope and limits

* 2,000 × 2,000 metres, 400 deterministic districts, nine named sites, five bridges, 536 starting caches, two possible shrinking-zone centres. The client recycles up to 25 district meshes and 32 visible loot displays. View distance 191 m. Each district fits 16-bit indices. AI decisions run less often than movement. Simulation supports 50 rivals for tests only.
* [Character and surface sources](ASSET_LICENSES.md) include CC0 human topology, a custom rig and two mesh resolutions, and four CC0 photo surfaces with Android import settings. Animation is procedural. Buildings are exterior cover. Village layouts repeat, vegetation is stylized, and gear visuals are simplified. Watch for clothing seams, camera clipping, crowd overlap, navigation stalls and terrain intersections. No audio, network, ads, analytics or account dependency in gameplay.
* Standalone flood test reached 157,825 samples with all 400 centres accessible. Tests cover pickups, healing, swap, jumping, game outcomes and seeded matches. Maximum generated district was 32,382 vertices. These are host checks, not measurements of mobile frame rate or RAM. This is an integration candidate, not a stable release.
