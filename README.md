# Ranbhoomi • The Nine Valleys

Unity 6000.3.22f1 Android source candidate 0.5.1. The earlier [relay](https://github.com/avinashverse6/Ranbhoomi/commit/f542037a463017334c17e7d09153b8868eb84090) and [fort](https://github.com/avinashverse6/Ranbhoomi/commit/91b668259cda412e3e07d9c84c82f78c521f2868) ran on the owner's Galaxy M02s. This expanded version still needs Unity compilation and a device test.

[Android renderer investigation, GLES preview and hand inspection](Docs/AndroidRendering.md)

[View the Blender asset gallery](Docs/README.md) · [Asset credits and hashes](ASSET_LICENSES.md)

## Play

In camp, tap the outfit name to select Nilan the ferryman, Tara the courier or Reva the warden. Tap the spawn name to choose a site. Settings starts at 15 rivals, with 5 for lower load and an experimental 30. New installs default to 540p and 30 FPS. Existing preferences carry over. Higher caps appear only for compatible refresh multiples. The FPS meter is optional and local.

* Left drag to move. Right drag to look. Toggle Sprint, Aim or Crouch. Jump animates a leap without vaulting cover. Hold Strike or Fire to repeat. Ranged targeting assists by horizontal angle and visibility, with immediate damage and a cosmetic trail.
* Take the nearby bow or find supplies in town. Taking a third weapon drops the equipped one. Tap the weapon name or use Pack to switch. Rarity affects attack power. Armour, helmet and shield reduce damage passively. Carry up to three remedies. Healing takes 1.8 seconds.
* On the north-up map, white dots mark caches, cyan marks the safe centre and boundary, amber marks a custom destination. Tap the minimap and choose a spot. Follow the turn guidance. Rivers slow movement away from bridges. The zone starts closing at 45 seconds. Be the last guard alive.
* Desktop checks use WASD, mouse drag, Shift, Space, C, F, E, Q, H, M and Escape. Settings, match count, wins and best eliminations are device-local. In-progress rounds are not saved.

## One owner-controlled Android check

After confirming sufficient free minutes in [Unity Cloud](https://cloud.unity.com/), reuse the existing manual target on feasibility/unity-armv7. Verify the intended commit, use a clean import and preserve existing signing, and start one build only. Do not enable automatic triggers or billing. Stop at a payment or upgrade request. Check RAN_RELAY_APK in the build log. The unchanged guard requires ARMv7 IL2CPP, GLES3 and an offline manifest screen. Target SDK 35, minimum 25, package org.avinashverse.ranrelay. ARM64 would need separate guard and device verification. A different debug key may block upgrade. Uninstalling erases local preferences and statistics.

Install the resulting APK from your private build history. Test in airplane mode at 540p/30 with the FPS meter. Check camp, loading, three simultaneous touches, pickup, swap, combat, zone, map markers, pause/resume, death and restart. Cross a bridge and a tile boundary. Record APK bytes, frame drops and thermal behaviour over three matches. A profiler or Android memory report is needed to assess peak RAM. The goals are under 1 GB each for APK and peak runtime RAM. No padding was added to reach 300–500 MB.

## Reproduce checks from the repository root

~~~sh
python3 Tests/SourceCheck.py
dotnet run --project Tests/Check.csproj
dotnet run --project Tests/Host/Host.csproj
blender -b -P Tools/GuardPreview.py
blender -b -P Tools/FortPreview.py
~~~

Use .NET 8 and Blender 4.3. The host harness runs the actual Courtyard methods with fake Unity device, timing, transform and draw APIs. Its temporary triangle dump feeds the fort preview. The previews go into Docs. They use Blender lighting and simplified materials. They are not Unity screenshots. The host tests cannot validate Unity API availability, importing, shaders, actual skinning, touch latency, signing or Android performance.

## Scope and limits

* 2,000 × 2,000 metres, 400 deterministic districts, nine named sites, five bridges, 571 starting caches, two possible shrinking-zone centres. The client recycles up to 25 district meshes and 32 visible loot displays. View distance 191 m. Each district fits 16-bit indices. AI decisions run less often than movement. Simulation supports 50 rivals for tests only.
* [Character and surface sources](ASSET_LICENSES.md) include CC0 human topology, a custom rig and two mesh resolutions, and 22 scene maps plus ten prop maps with Android import settings. A sampled normal map adds inexpensive relief to stone. The rig blends procedural idle, stride, sprint, crouch, airborne and attack poses. Eighteen halls and sixteen archways allow passage. Remaining houses, towers and tents provide exterior cover. Landmark plans vary, but the scenery still repeats and gear is stylized. Watch for clothing seams, camera clipping, crowd overlap, navigation stalls and terrain intersections. No audio, network, ads, analytics or account dependency in gameplay.
* Standalone flood test reached 157,986 samples with all 400 centres accessible. Tests cover pickups, healing, swap, jumping, game outcomes and seeded matches. Maximum generated district was 40,632 vertices. These are host checks, not measurements of mobile frame rate or RAM. This is an integration candidate, not a stable release.


## Valley craft

Three sets of face and body proportions share an eleven-joint rig. Each has its own distant mesh. The new landscape shader blends grass, mud, rocky slopes and a pebble shore. Wind moves the baked foliage cards. Water uses scrolling ripples and a sky sample. A pool of 36 displays draws nearby set dressing from 1,678 placements within a 62 m search radius. Decorative furniture and closed doors have no independent collision or interactions. The two entrances in each caravan hall stay open.

## Device risks to check before release

The three district programs use at most eight samplers each. Verify shader compilation, foliage edges, overdraw and frame pacing on the target GPU. The CPU harness does not render. Watch for stutter when loading a district, hard stair transitions, clothing intersections, hovering leaves and camera clipping inside halls. The character poses use an authored eleven-transform rig with no motion-capture clips or foot locking. The bundled assets are well below the requested size range. There is no measured peak Android memory or FPS figure. The existing single-ABI guard remains unchanged.
