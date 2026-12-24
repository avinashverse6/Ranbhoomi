# Android rendering investigation · 0.5.1

## What was observed

The owner reported a roughly 11 MB APK and black terrain, vegetation and buildings in 0.5.0 on an Adreno 506. UI, character and some trim still had colour. The original APK, Editor import report and GPU logs were unavailable here. The exact device-side trigger is unresolved.

In [Monsoon Fort](https://github.com/avinashverse6/Ranbhoomi/blob/91b668259cda412e3e07d9c84c82f78c521f2868/Assets/Resources/Sandstone.shader), one grain sample modulated vertex lighting with a 0.7 base term. In [0.5.0](https://github.com/avinashverse6/Ranbhoomi/tree/bd47c3b09052d96fe1a14a8c00c962a4a8632858/Assets/Resources), the masonry shader declared 14 samplers and directly multiplied the wall, wood and rock colours by texture samples. The terrain and foliage shader multiplied all land and leaf colour by samples too. A zero sample therefore gives black on those surfaces while cloth retains colour and trim can bypass texturing. This matches the symptom. GLES3 permits 14 samplers, so the count alone does not establish a driver failure.

All 32 source images are present in Resources and reachable through 22 scene and ten prop bindings. Unity normally includes Resources even for dynamically constructed names. The previous Android overrides used automatic compression and 512 or 1024 caps. A source JPEG size cannot establish the imported size or whether Unity omitted data. The old guard verified ABI and permissions only. To inspect an existing private APK locally, run python3 Tests/ApkAudit.py followed by its path. ZIP entries can quantify compressed Unity archives but cannot identify all individual packed textures.

## Changes and cost

Three district submeshes now separate opaque surfaces, landscape and cutouts. This can cost one more draw per visible district. The fragment programs use full float precision, eight or fewer samplers per pass and base colours independent of albedo. Missing or black alpha masks may still remove a leaf. The Android import overrides request RGB24 and RGBA32 without streaming. The conservative texture-only calculation at four bytes per texel including mips is 74.67 MiB. This excludes engine, render buffers, meshes, load-time copies and driver overhead. Total RAM and APK size are unmeasured.

All five shaders live directly in Resources with explicit C# loads. The Android guard checks dimensions, formats, editor shader errors, and per-file packed entries. An absent report entry fails verification. RAN_TEXTURE records imported formats and dimensions. RAN_PACK records BuildReport bytes, which can exclude separately streamed data. RAN_ART includes the total APK size. No online diagnostics are used.

## Offline checks before any new phone build

![Kesar GLES software render](Kesar-GLES.jpg)

This 960 × 540 Mesa GLES software test uses C# district geometry, the project fragment bodies with GLSL aliases and a reference vertex stage. The camera, flat sky, 512-pixel samples and static lighting are test inputs. The test omits Unity translation, Android imports, props, actors and HUD. It is independent of the Blender gallery.

![Upper row uses textures, lower row forces black albedo](Surface-GLES.jpg)

Columns show meadow, water, stone, plaster, rock, wood, cloth, trim, canopy, shrub, grass and fern. The lower row forces black RGB with opaque alpha and preserves separate cutout masks. Dark backgrounds on cutouts are discarded pixels.

![Socket inspection in Blender](Grip-Blender.jpg)

The crop shows the three detailed hand meshes and held prop exported by the host, rotated into grip space. Cropped sleeves end at the inspection boundary. The grip now follows the same forearm as the closed fingers. The test samples 45 arm targets per mesh and checks finger distance and head-centre clearance. Distant meshes approximate the grip. This cannot rule out all intersections, including during blends or with armour.

Run from the project root on Linux with .NET 8, Mesa EGL, Python with NumPy, Pillow and PyOpenGL, and Blender 4.3. Run the host to completion before the render scripts read its temporary files.

~~~sh
python3 Tests/SourceCheck.py
dotnet run --project Tests/Check.csproj
dotnet run --project Tests/Host/Host.csproj
python3 Tests/Grip.py
python3 Tests/Surface.py
blender -b --python-exit-code 1 -P Tools/GripPreview.py
~~~

The next engine check is to open Courtyard in an authorized Unity 6000.3.22f1 Editor with Android active, inspect the imported images and shader messages, and compare the same location in Play mode. A physical M02s remains necessary for Adreno rendering, touch latency, frame pacing and memory. No new cloud job was started.
