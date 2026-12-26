# Dhara · offline Android survival

Native Android candidate with Filament and gltfio 1.56.0 (Apache 2.0). The local 2 km survey includes the irregular playable coast, nine starting areas, furnished houses and three crossings. The project uses portable geometry and CC0 imagery. See Provenance.md and Valley.md for the prior source registers. The registers include earlier authoring tools and unused reference materials. This build contains no previous engine runtime.

Choose a character, start and population. Drag left to move and right to look. Pick up a bow at spawn, swap between two slots, use remedies and find a vest. Approach a cart and select Ride. Tap Exit to leave it. Tap the minimap to mark a destination. Stay inside the moving refuge boundary. The last survivor wins. Local settings control handedness, sensitivity, button scale, FPS display and frame cap. A cap is a request. The 30-rival option is experimental.

The workflow builds separate signed test APKs, verifies ABI, launch activity, contents and permissions, and checks a software-rendered emulator before uploading test artifacts. Ephemeral test keys change on rebuild. A conflicting install may require uninstalling and losing local stats. No release signing, external login or online features.

The map streams a 3 by 3 district window. Compact distant actors share mesh data. Terrain and clothing use KTX2 ETC1S. Cutout foliage uses PNG. Structural collisions are approximations. Furniture is decorative, upper floors are scenery, wind carts use arcade movement, and rivals can get stuck. No audio. Software rendering cannot establish physical GPU compatibility, memory or sustained frame rates. The older emulator graphics translator failed a lit shader uniform limit. CI uses ANGLE.
