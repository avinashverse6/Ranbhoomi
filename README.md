# Dhara · offline Android survival

Native Android candidate with Filament and gltfio 1.56.0 (Apache 2.0). The local 2 km survey includes the irregular playable coast, nine starting areas, furnished houses and three crossings. The project uses portable geometry and CC0 imagery. See Provenance.md and Valley.md for the prior source registers. The registers include earlier authoring tools and unused reference materials. This build contains no previous engine runtime.

Choose a character, start and population. Drag left to move and right to look. Pick up a bow at spawn, swap between two slots, use remedies and find a vest. Approach a ride and select Ride. Tap Exit to leave it. Tap the minimap to mark a destination. Stay inside the moving refuge boundary. The last survivor wins. Local settings control handedness, sensitivity, button scale, FPS display and frame cap. A cap is a request. The 30-rival option is experimental.

The workflow builds separate signed test APKs, verifies ABI, launch activity, contents and permissions, and checks a software-rendered emulator before uploading test artifacts. Ephemeral test keys change on rebuild. A conflicting install may require uninstalling and losing local stats. No release signing, external login or online features.

The map streams a 3 by 3 district window. Compact distant actors share mesh data. Terrain uses locally blended scan atlases. Masonry, props and clothing use KTX2 ETC1S. Cutout foliage uses PNG. The sky is a cube projection of the credited HDR panorama. Directional shadows use a single 1024 map with 34 m range. Structural collisions are approximations. Furniture is decorative, upper floors are scenery, wind carts use arcade movement, and rivals can get stuck. No audio. Software rendering cannot establish physical GPU compatibility, memory or sustained frame rates. The older emulator graphics translator failed a lit shader uniform limit. CI uses ANGLE.

## Field build 0.2

The custom cast uses fitted eye surfaces, shaped travel mantles and sewn packs on the same joint frame as the glTF body. The hand and held item move with the forearm. Facial expressions, hand articulation during strikes and foot locking are still limited. Nearby crown and fern meshes share geometry across instances. More distant trees use intersecting foliage cards. Soil, crop, rock and track masks blend the CC0 scans in sunlight.py. Most ground atlases are 1024 square, with 2048 atlases for settlements and crossings. The lighting pass combines the credited sky, directional shadows and precomputed ground occlusion.

The Android workflow compiles both ARM variants, checks signatures, ELF architecture, permissions and asset contents, then installs the x86_64 sibling on the emulator. It checks frame submission after startup and resume, enters the game and exercises the controls. The two PNG captures show the emulator's actual frames. The separate Java simulations cover 18 complete seeded matches, all starts, bridges and house passages. They do not measure real hardware speed. The workflow runs on a public repository. Its test artifacts are not confidential.

## 0.3.0 development branch

Courier uses the modern outfit, a 75-joint skin and authored glTF actions. Alternate outfits and rivals retain the lighter procedural rigs. The three ride types use a shared control scheme. Interact near a ride, steer with the movement stick and exit using the ride button. There is one detailed display slot per ride type. Seat placement uses rest-height estimates, without animated rein constraints. Tight passages, changing mounts, crouch travel and directional foot contact still need device review.

Light uses a 405-line target without dynamic shadows. Balanced uses 540 with FXAA and Detail allows 720 with dynamic shadows. All are limited by screen size. The optional meter counts graphics submissions per second. Actual display refresh, heat, frame delivery and memory use require independent measurement.

District file reads run on one worker. Filament updates and entity attachment stay on the engine thread. Content-addressed images share package storage. A first image read, asset parsing, new prop allocation and texture uploads may still stall. Two resource loaders keep separate caches. Encoded texture reuse does not guarantee GPU deduplication.

## 0.3.1 performance study

Light targets 324 lines for the world while preserving native UI. It uses the 10,763-triangle travel outfit with named joint remapping, lighter material inputs and tighter prop visibility. Balanced and Detail retain the full Courier. The travel mesh shares the existing character credits. The emulator benchmark compares the 0.3.0 Light configuration and the new profile using the same seed and camera before recording input. Submission timing is separate from SurfaceFlinger presentation. Scene renderables are not GPU draw calls. Neither metric predicts phone performance.

## 0.3.2 presentation and material comparison

Light uses terrain colour baked into local tile maps and simpler foliage shading. Structures, equipment and actors stay dynamically lit. The x86 benchmark compares static materials at identical 324-line resolution with the same player LOD. It isolates one shading change, and is not a phone performance test. The corner map now follows a 320 m area around the player. Tap it to access the full valley. Character heading follows movement outside of aiming or action. The camera retracts on contact and returns gradually. These changes do not implement foot IK.
