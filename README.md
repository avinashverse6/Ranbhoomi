# Ranbhoomi • Dhara Valley

Unity 6000.3.22f1 Android source candidate 0.6.0. The earlier [relay](https://github.com/avinashverse6/Ranbhoomi/commit/f542037a463017334c17e7d09153b8868eb84090) and [fort](https://github.com/avinashverse6/Ranbhoomi/commit/91b668259cda412e3e07d9c84c82f78c521f2868) ran on the owner's Galaxy M02s. This expanded version still needs Unity compilation and a device test.

[Historical Android renderer investigation, GLES preview and hand inspection](Docs/AndroidRendering.md)

[Earlier Blender asset gallery](Docs/README.md) · [Asset credits and hashes](ASSET_LICENSES.md)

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
python3 Tests/Surface.py
~~~

Use .NET 8 and Linux with Mesa EGL, NumPy, Pillow and PyOpenGL. The host exercises Courtyard with simulated Unity APIs including Resources.Load. Surface.py translates the fragment calculations for software GLES and consumes the host triangle dump. Run it after Host. These checks do not validate Unity import, shader cross-compilation, device touch latency or Android performance.

## Dhara source and scope

* The [Blender source credits](Docs/DharaSources.md) supplement [the runtime kit](ASSET_LICENSES.md). The prebuilt Dhara.bytes in Resources is sufficient for Unity. Re-export requires the separate original packed Dhara.blend and adjacent basin.npz. To regenerate the latter, run Tools/DharaLand.py with NumPy, Pillow and SciPy in a separate working directory. From this repository run `blender -b /path/to/Dhara.blend --python-exit-code 1 -P Tools/DharaBake.py`. This creates a coastal master in the temporary folder and replaces the district pack. Keep the original master for subsequent exports.
* The 2 km square survey now surrounds a winding coast. The playable mask spans approximately 1,912 by 1,900 m and covers 2.69 square km including inland water at 4 m sampling. The corners are sea. Roads, field colours, terrain triangles, shore limits and the map share the same survey. Three timber crossings, nine starts, two final circles, seeded outdoor supplies and interior loot replace the grid layout. The AI uses bridge waypoints and local avoidance. It can still get stuck at doors or wade across water.
* 363,974 architectural triangles are packed by centroid into 400 separately compressed districts. Up to 25 meshes are active. Districts peaked at 41,689 vertices in the host. The 5 m flood with one-metre substeps reached 106,893 samples including approaches to all sites. The test includes 99 ground-floor passages and three full deck lanes. Collision uses simplified footprints. Upper floors are scenery. Canopies and crops use crossed cards. The mobile conversion omits individual field rails and simplifies rocks and furniture.
* The host checks 5, 15, 30 and 50 opponents, plus twelve simulated full matches across four seeds at three time steps. Only 5, 15 and 30 are selectable. Simulation timing is unrelated to Android frame rate. No audio, network, tracking or accounts are needed.

## Valley craft

Three sets of face and body proportions share an eleven-joint rig. Each has its own distant mesh. The new landscape shader blends grass, mud, rocky slopes and a pebble shore. Wind moves the baked foliage cards. Water uses scrolling ripples and a sky sample. A pool of 36 displays draws nearby set dressing from 1,164 placements within a 62 m search radius. Decorative furniture and closed doors have no independent collision or interactions. The two entrances in each house stay open.

## Device risks to check before release

The three district programs use at most eight samplers each. Verify shader compilation, foliage edges, overdraw and frame pacing on the target GPU. The CPU harness does not render. Watch for stutter when loading a district, hard stair transitions, clothing intersections, hovering leaves and camera clipping inside halls. The character poses use an authored eleven-transform rig with no motion-capture clips or foot locking. The bundled assets are well below the requested size range. There is no measured peak Android memory or FPS figure. The existing single-ABI guard remains unchanged.
