# Asset record for The Nine Valleys

## Human mesh

[MakeHuman HM08 base.obj](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) explicitly declares its September 2020 CC0 release in its file header. Credit Data Collection AB, Joel Palmius and Jonas Hauquier. The source SHA-256 is checked in Tools/weave.py. The game contains adapted mesh data only. No MakeHuman program code or tools are included.

Rebuild using Python 3 and NumPy with python3 Tools/weave.py /path/to/base.obj from the project root. The generator selects the human head, hands, eyes and clothing topology, reshapes and colours it, builds layered cloth, hair, gaiters, sash and armour, assigns joint weights and writes Guard.bytes and the clustered Scout.bytes. The custom eleven-transform skeleton and procedural movement are in Carving.cs. No third-party motion clips.

## Environment

[Poly Haven's asset license](https://polyhaven.com/license) dedicates the assets to [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Only the 1K diffuse JPG from each asset is bundled. Each author's credit was checked against the official asset metadata. The respective file lists provide the download provenance.

| File | Author | SHA-256 |
| --- | --- | --- |
| [Grass Path 2](https://polyhaven.com/a/grass_path_2) · [files](https://api.polyhaven.com/files/grass_path_2) | Rob Tuytel | 7f30b163739435c11f500f3818c7bb4922bab5f2734cc9ba6dd36817f0c9a8ab |
| [Brown Mud Leaves 01](https://polyhaven.com/a/brown_mud_leaves_01) · [files](https://api.polyhaven.com/files/brown_mud_leaves_01) | Rob Tuytel | c598c555f13cd5328409fd5e2a45496a26e319e52299e3959042f1449c2f1b06 |
| [Sandstone Blocks 05](https://polyhaven.com/a/sandstone_blocks_05) · [files](https://api.polyhaven.com/files/sandstone_blocks_05) | Rob Tuytel | d17c322d9e793ab9fc198948a34f2632595560471ff8714f2b0e052bc75c9ee3 |
| [Wood Table 001](https://polyhaven.com/a/wood_table_001) · [files](https://api.polyhaven.com/files/wood_table_001) | Dimitrios Savva, photography and Rico Cilliers, processing | 460dd08d240f4a1f02982415048c3c5c200f385db212da18dc7e2df68bf4d0be |

Structures, foliage geometry, fictional equipment, interface and terrain generation are original project work. No external audio or game-specific material. Unity's runtime and built-in modules remain subject to Unity terms. The asset dedications do not license unrelated project code.

## Highlands update

The following additional [Poly Haven assets](https://polyhaven.com/license) are CC0 1.0. Downloaded maps are unmodified 1K files. Authors and download entries were checked against the official metadata and files APIs. No website text, branding or example renders were copied.

| Asset and metadata | Contributors | Use |
| --- | --- | --- |
| [Island Tree 01](https://polyhaven.com/a/island_tree_01) · [files](https://api.polyhaven.com/files/island_tree_01) | Rob Tuytel, Rico Cilliers | Reduced trunk and sampled leaf cards, diffuse and cutout |
| [Fern 02](https://polyhaven.com/a/fern_02) · [files](https://api.polyhaven.com/files/fern_02) | Rob Tuytel, Rico Cilliers | Fern C geometry, diffuse and cutout |
| [Namaqualand Boulder 03](https://polyhaven.com/a/namaqualand_boulder_03) · [files](https://api.polyhaven.com/files/namaqualand_boulder_03) | Jenelle van Heerden, Dario Barresi | Reduced boulder and photo surface |
| [Plastered Wall 03](https://polyhaven.com/a/plastered_wall_03) · [files](https://api.polyhaven.com/files/plastered_wall_03) | Rob Tuytel | Hall walls |
| [Fabric Pattern 07](https://polyhaven.com/a/fabric_pattern_07) · [files](https://api.polyhaven.com/files/fabric_pattern_07) | Rob Tuytel | Woven clothing and canopy colour 1 |
| [Leather Red 02](https://polyhaven.com/a/leather_red_02) · [files](https://api.polyhaven.com/files/leather_red_02) | Rob Tuytel | Leather colour 1 |
| [Sandstone Blocks 05](https://polyhaven.com/a/sandstone_blocks_05) · [files](https://api.polyhaven.com/files/sandstone_blocks_05) | Rob Tuytel | OpenGL normal map for surface relief |

Tools/Canopy.py reads local 1K glTF and matching BIN pairs named by asset ID. It clusters rock and trunk vertices and samples 410 leaf regions. The game ships the resulting Grove.bytes. The original multi-million-triangle tree is excluded. To regenerate, run python3 Tools/Canopy.py DIRECTORY with NumPy and SciPy. Source pair SHA-256 values follow.

* fern_02.gltf — 33974295ee19670af4877705fc7d91f33f42d6302f0d44a625e072271223031f
* fern_02.bin — fe1abb762bcbbc7ad9e86925c8080437a62add257d9280e9142fdc85c226e64c
* island_tree_01.gltf — 78e905a40670bfabb2760601d4d9a6c17193a50d68e6271c66893eb7bd75906d
* island_tree_01.bin — 1faa817b46e24ed6fc90d3ec72188a0dc5ac75e82c89b3dd3c5fdaecf7cc005c
* namaqualand_boulder_03.gltf — 14560936aaad68da0c0fc549b54c67bba4cd573dfe5b07f92835b9ca044a0092
* namaqualand_boulder_03.bin — d24151021ed310fe3207f1b5964bff22b583e77d2617427a88b5dcbc0447a475

Run Tools/weave.py with the same HM08 source and optional final argument 0, 1 or 2 for Nilan, Tara and Reva. Each invocation produces a detailed mesh and a corresponding distance mesh (Guard/Scout, Ranger/Runner, Court/Elder). Joint poses are animated with project-authored math. No external motion clips are bundled.

### Additional bundled texture SHA-256 values

* fabric_pattern_07_col_1.jpg — aeb7a1487b77aec55e39de662def4d371f5c7c617f62d1f291d7f9932ffebdc9
* fern_02_Alpha.jpg — 4d8c4d57373651e500f1a3b2071cd59d2d9cc031bc30ff73bc8a5d2b2c91571a
* fern_02_Diffuse.jpg — a828a6e7b4c01c826911e2eac4b3afc7457dab7b3b392a31c681ed88b7d50029
* island_tree_01_leaves_alpha.jpg — 554272801b722756a02a32530ea12bae1a2a46fb72c1d294cd2751817ae5ea95
* island_tree_01_leaves_diff.jpg — f56d762a1507754752abf164cc12acbc1e87ce87fa609ac44b98a1b0037c89d8
* leather_red_02_coll1.jpg — 8b4f967175754b7224c98cfb3f048105dbf3dd7b265c6954f7729ef0f2691112
* namaqualand_boulder_03_Diffuse.jpg — cd1a44c22932eb18a5989474f60bdccd622a1fdb0854fd69899a32ab8efe3bd4
* plastered_wall_03_Diffuse.jpg — 3d60687bae1d9cd2c14a46c4b2673e0fe753cf4b5eb82c22cc399271e16d8d5b
* sandstone_blocks_05_nor_gl.jpg — ab42361855310d8de9b11470c6b21e512c9926decd5548dc9e9d72bd6cc06f3e

## Valley craft update

Poly Haven [asset license](https://polyhaven.com/license), CC0 1.0. The original file downloads were verified against the official file API. The repository includes reduced geometry, diffuse maps, an HDR panorama, and transparent renders of plant geometry. The tree bake uses Island Tree 01 credited above. No remote downloads occur at runtime.

| Asset | Contributors | Use |
| --- | --- | --- |
| [Wooden Crate 01](https://polyhaven.com/a/wooden_crate_01) · [source files](https://api.polyhaven.com/files/wooden_crate_01) | James Ray Cock | Furniture and prop mesh |
| [Wooden Stool 02](https://polyhaven.com/a/wooden_stool_02) · [source files](https://api.polyhaven.com/files/wooden_stool_02) | Kuutti Siitonen | Furniture and prop mesh |
| [Small Wooden Table 01](https://polyhaven.com/a/small_wooden_table_01) · [source files](https://api.polyhaven.com/files/small_wooden_table_01) | Ulan Cabanilla | Furniture and prop mesh |
| [Brass Pot 01](https://polyhaven.com/a/brass_pot_01) · [source files](https://api.polyhaven.com/files/brass_pot_01) | Rico Cilliers | Furniture and prop mesh |
| [Wicker Basket 01](https://polyhaven.com/a/wicker_basket_01) · [source files](https://api.polyhaven.com/files/wicker_basket_01) | Kuutti Siitonen | Furniture and prop mesh |
| [Large Castle Door](https://polyhaven.com/a/large_castle_door) · [source files](https://api.polyhaven.com/files/large_castle_door) | Tina | Furniture and prop mesh |
| [Barrel 03](https://polyhaven.com/a/barrel_03) · [source files](https://api.polyhaven.com/files/barrel_03) | Serhii Khromov | Furniture and prop mesh |
| [Ceramic Pot](https://polyhaven.com/a/ceramic_pot) · [source files](https://api.polyhaven.com/files/ceramic_pot) | Aron Łyczek | Furniture and prop mesh |
| [Wooden Ladder 02](https://polyhaven.com/a/wooden_ladder_02) · [source files](https://api.polyhaven.com/files/wooden_ladder_02) | JN_3DPRINTINGNERD | Furniture and prop mesh |
| [Rock 07](https://polyhaven.com/a/rock_07) · [source files](https://api.polyhaven.com/files/rock_07) | Jenelle van Heerden | Rock mesh |
| [Grass Ground](https://polyhaven.com/a/grass_ground) · [source files](https://api.polyhaven.com/files/grass_ground) | Charlotte Baglioni | Surface |
| [Rocky Terrain 02](https://polyhaven.com/a/rocky_terrain_02) · [source files](https://api.polyhaven.com/files/rocky_terrain_02) | Amal Kumar | Surface |
| [Ganges River Pebbles](https://polyhaven.com/a/ganges_river_pebbles) · [source files](https://api.polyhaven.com/files/ganges_river_pebbles) | Amal Kumar | Surface |
| [Red Sandstone Wall](https://polyhaven.com/a/red_sandstone_wall) · [source files](https://api.polyhaven.com/files/red_sandstone_wall) | Amal Kumar | Surface |
| [Brown Mud 03](https://polyhaven.com/a/brown_mud_03) · [source files](https://api.polyhaven.com/files/brown_mud_03) | Rob Tuytel | Surface |
| [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) · [source files](https://api.polyhaven.com/files/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest | Sky |
| [Wild Rooibos Bush](https://polyhaven.com/a/wild_rooibos_bush) · [source files](https://api.polyhaven.com/files/wild_rooibos_bush) | James Ray Cock, Jenelle van Heerden | Plant bake |
| [Grass Medium 01](https://polyhaven.com/a/grass_medium_01) · [source files](https://api.polyhaven.com/files/grass_medium_01) | Rob Tuytel, Rico Cilliers | Plant bake |

SHA-256 values of new bundled art files

* Canopy.png — 52e8e416f407d2f3f1ebf44285ac6bb780dd0a8ba2b2e15c3994323b512d847a
* Thicket.png — 18cd9728ddd7ea61333d344e31c6dca444c9d2c015082d1ffa5568b3146514fe
* Tuft.png — cb8ade5262b673d78f3c8a753df7bc79f7fa5ebb5d2f84d7d472b9b95438b214
* wooden_crate_01.jpg — 16653f4abaf4c1d9bca94bde3bd8c54d0ea9a5298d1648abcf57de1f7ecc34cc
* wooden_stool_02.jpg — 591d92444c37bc2e7ba106e4f4e267f55d43cea517ac8ea6f54cd5bfadd5cbca
* small_wooden_table_01.jpg — ef587bffaf9f65ec81e0777fa6f25d835ed354cef055669c8a783086fd45b9dd
* brass_pot_01.jpg — 6694da42ed8df023265a8245e125fb5048ea6ff998fdc8fc0ece6d61ca359780
* wicker_basket_01.jpg — 15156c7855d5642f6bb594edfad5bcdcfe11f87f3e109956cb9e8fdb15fef921
* large_castle_door.jpg — 06b9640df9702ceee23cfd042e858ca03b8c68818a691c55d4ea2a65258db97a
* barrel_03.jpg — 62feb27dfa9a0daf3f323fdc1ddc2d8e4a5996cf2c72fe50197b55c2b9cba7f3
* ceramic_pot.jpg — 583e49e8be2ba460700f2dcd6466ab347f5285ccc651dd9054b59ef6a78d812b
* wooden_ladder_02.jpg — 3c99e631dd30fb0d707a913fd7ffcd0d9f05161f73a93870d8ff499e78338254
* rock_07.jpg — 8ff1965aa1664cc4abcc0131c44ee2b97ab14d6e131d7a51429ff261eeb101c8
* grass_ground.jpg — 4272bddc71a7fa659d1deeb13a9df8c42e68a5ac8cde7523187e4a081e028258
* rocky_terrain_02.jpg — 9b042fe0618ffbc3650592456d7d8d265ba9a1cb5ce802f5f1d86b7ee79508a1
* ganges_river_pebbles.jpg — 4284c19b6a546c8536a2d5383e5dcdbbae83ab6c2c337c7a0fb25284b0bea419
* red_sandstone_wall.jpg — 3737c95a2b53353f50bcc36d591eb23ec6abcf3cbaa49a16e97099e014428fea
* brown_mud_03.jpg — 57a87dae26769677578ab53b8829fe9b1e4dfec1ae1726f2942ce99fc73f400b
* kloofendal_48d_partly_cloudy_puresky.hdr — 5244534e9cf5b606f2ff513aa00ddb161b0a4826ffd88a0d3bd03ac29247d198
* Market.bytes — cca88949c4dd84d8d5362f35f0f71503255742e0a7fde39f70b61297fd176eba

## Native field build

This register also covers earlier authoring work. Native inputs are the files in data/. The sky, leaf and fern masks, ground scans and leather crop retain the CC0 terms cited above. Additional eye relief, folds, woven travel mantles and leather pack meshes are original adaptations generated in wardrobe.py. District, body, cart and item geometry is packaged by pack.py. The build includes no runtime from the prior engine.

## Direct GLES branch additions

The original pack mesh in apparel.py uses the same fabric_pattern_07 and leather_red_02 cloth and leather sources as the outfit. The tiled roof uses red_sandstone_wall colour variation, with original mathematical tile relief. The shadow sheets derive from the local Courier mesh and its own animation samples. No new third-party media is included.

## Courier asset audit and retarget

The HM08 generator above describes legacy geometry. The current native Courier and travel LOD already use the MakeHuman system outfit, eyes, hair and default rig, as listed in assets/Notices.txt. The exporter identified the existing colour maps as 512 pixels for skin and clothing and 128 for hair and eyes.

[MakeHuman system pack](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) lists eyebrow004, brown, young_asian_male, male_casualsuit05 and short04 individually under CC0. cast/hashes records actual uncompressed PNG SHA-256 from makehuman_system_assets_cc0.zip. Adaptations use 2048 skin and suit, 1024 hair with alpha and 512 brow and iris-adjusted eye maps. No generator or Blender add-on is shipped. The listing establishes the licence, not whether the textures were photographed.

[Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html), CC0 1.0, via [KinemIQ v1.0](https://github.com/Kinemiq/free-game-animations/releases/tag/v1.0) GLB archive SHA-256 64ca5ab4a92c9da079c5e88ca509391b0a58a24ccf2a1307b16e2f0fc6b23ffc. Walk_forwards.glb SHA-256 24413d093c5affdfd60706282bcfcace7a4aa6446f8d2ccc4513d1e7e2bacc45 and Run_jog_forwards.glb f0c256c391a014cac5f88e0eef32d846a238697b66910621824af53c74161d90. In cast/ with GLB/ present run blender -b -P bake.py using Blender 4.3.2. Only the derived leg trajectories enter gait.py. Original upper body and fictional actions remain. cast/contact.py checks the exported left shoe cycle and approximate stride on level ground. This does not test slopes or all contact transitions.

### Full-body motion experiment

The current Blender export is cast/body.py and body.json, superseding the historical leg samples. It also reads Idle_relaxed.glb (SHA-256 b17c79cd81730ac55c99d8adb53ad37d32bc270a9b7e4dd248f0d02d81add7cb) from the same verified CC0 motion archive. Relative segment vectors remove forward root travel. Detrended pelvis sway, torso orientation, neck direction, arm and leg axes are transferred, retaining local hand and item articulation. The runtime measures travelled distance for phase and approximates floor slope under the ankles. Contact tests cover both shoe loops and left stride on level ground. No facial blend shapes are present in these exports. The near island tree and fern retain the same licensed geometry with normals derived from the crown volume.

### Studio head and meadow evaluation

Blender Studio [Human Base Meshes 1.4.1](https://mirror.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) archive SHA-256 811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515. The collection "Head (Animation) - Realistic" identifies its license as CC0 in Blender 4.3.2. studio.npz contains the adapted triangulated GEO-head_animation_realistic, fitted at the eyes and collar with projection coordinates for the previously credited skin. Head/neck weights added during export. Hair, eye globes, clothed body and original item sockets remain on the previous rig.

Poly Haven [CC0](https://polyhaven.com/license) [Grass Medium 01](https://polyhaven.com/a/grass_medium_01), [Grass Medium 02](https://polyhaven.com/a/grass_medium_02), [Grass Bermuda 01](https://polyhaven.com/a/grass_bermuda_01). The three meadow data files respectively use glTF 1K mesh indices 3, 0, 9 with diffuse and alpha packed into WebP. Source downloads verified against the official catalog MD5 entries. cast/meadow.sha256 records SHA-256 for original inputs. Unqualified grass .jpg filenames there denote EXR alpha downloads stored under local aliases. Material rendering uses diffuse and cutout only. Nearby copies reuse geometry, no GPU instancing.

### Residential and caravan study

district.py contains original joinery, rugs and stair geometry. Cloth, wood, hide, patina and mineral relief use the credited local Poly Haven assets. Bay coat grain is seeded original noise. Ride skeletons and sockets derive from the original project art. The larger Bell silhouette is an edit of the fictional visual prop, with the hand contact area unchanged.

The Pushpak ferry, silk canopy, streak and timing curves are original visual game art authored in arrival.py, pack.py and mobile.py. They use no external media. The Cast variation derives from the project's original ReedReach animation.

### Rocketbox clothed avatar trial

[Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Avatars/Adults/Male_Adult_07), Microsoft 2020, MIT. See cast/Rocketbox.txt and the packaged Notices.txt. Only Adult 07 facial FBX (no animations imported) and the three matching colour surfaces. Blender 4.3.2 triangulation and neutral pose adapted to the existing game bind matrices. 80 source bones and 176 shape keys. The runtime omits the shape keys, maps face joints to the head and retains the game's existing 19 motion clips, backpack, item geometry and socket palette. The 7,588 triangle character is shared between lobby and close travel. Distant opponents retain previous meshes. No separate authored Rocketbox LOD assumed.

Original SHA-256 checks against the official repository tree (Git blob identities verified before conversion)

```
LICENSE.md 17474e386e0b9e1a700cc3d06b2b0882a2c376d9c6b49c7f8274409b8f8d2352
Male_Adult_07_facial.fbx 6fbd1cd44b6145fce3caf18fdd22ccbd00fad2a019b3bf489be7e9c031269b0f
m013_opacity_color.tga d5b075decc3904150c0af6afabae65bd66ceb8a5c6b192e93557e094f9af605d
m013_head_color.tga a3db4a4013f39b2e38f307588b5353398e08b6fa017f5e2554287be19f454789
m013_body_color.tga 60aa05b5c4bca75696619faba64e9601eb8ad13911b0ae5c541ef420a830f268
```

### Dyers Lane

[CC0](https://polyhaven.com/license) from Poly Haven. [Modular fort](https://polyhaven.com/a/modular_fort_01) gate and two cropped-length wall sections, [painted cabinet](https://polyhaven.com/a/painted_wooden_cabinet) and [stump scan](https://polyhaven.com/a/tree_stump_01). Blender 4.3.2 exported transformed geometry and UVs from glTF with indexed 1K diffuse images supplied separately to the bake. Cabinet near and far geometry share one texture. The stump was reduced from 41,046 triangles to 451. No source scene, unused tower or external runtime download. SHA-256 of used inputs, after matching the original provider's MD5 values

```
829ac97d4c5c5672d3055d772e0ef4b545ad93cb4b639296f34e3ddf04cf9faf modular_fort_01.gltf
fe5811560cf0471321fe6af08114f279a7f957412b8aa6e2c224112990760556 modular_fort_01_trim_diff_1k.jpg
de86e71af4cd5b37006914a8e7ae7de59b245b73364317f1886285a6aa797f57 modular_fort_01.bin
ce04543cdb10e05fe9c2cc08e9c118b16c1c717a07bcbfac9b99859465c8d1ed painted_wooden_cabinet.gltf
1023d773d84c42f2709ec297247d90b0e2833e37241fbe852e2f33b41ae10cda painted_wooden_cabinet.bin
2dbed9f9ec8e49fc2e87de8cd86e2029a80e9001b5102b4e47c7dfa913f34d89 painted_wooden_cabinet_diff_1k.jpg
8bdefadca0688e9b3fd91b4d12f341918b0a3670c25537c18a777fa51bb90bea modular_fort_01_wall_diff_1k.jpg
9c66ba87d693f35eb404acaa96e0eeff831c295b61a0a903795584cbcc3527c9 tree_stump_01.gltf
b4d9ca70b3c908c4a638fbd6a23ed96c84055bbbf14cf44b89e31ad59fa21e0a tree_stump_01.bin
781ebe420ac4d84f2e44b9e9937a596e3d5d90711d978a1392f8bf3771b5bf31 tree_stump_01_diff_1k.jpg
```

### Modular fort surface detail
Poly Haven [Modular Fort 01](https://polyhaven.com/a/modular_fort_01), [CC0](https://polyhaven.com/license). The existing wall UVs and base colour use the same asset. The following original files matched the [asset manifest](https://api.polyhaven.com/files/modular_fort_01) MD5 values. SHA-256 recorded below.
* [OpenGL normal](https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/modular_fort_01/modular_fort_01_wall_nor_gl_1k.jpg) 6e8b0e1abac9c6ab0f9a36c04300ea3d0ca83dede3b49485c969a71494ce8d53
* [Ambient occlusion, roughness, metallic](https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/modular_fort_01/modular_fort_01_wall_arm_1k.jpg) 6d3327658794a90fc1b52c19dfbb57059b7ea9801f59abd13417e4be7bf40a34

cast/stonepack.py packs normal XY, occlusion and roughness into cast/wall_nx_ny_ao_r.png. Stone is treated as a dielectric. These data channels are linear, independently filtered and unrelated to transparency. No download occurs during build or play.

## Dyers Lane architectural study

[Android geometry](https://developer.android.com/games/optimize/geometry) and
[texture guidance](https://developer.android.com/games/optimize/textures)
inform the use of geometry for silhouette, apertures and deep reveals, repeated UVs
for fine relief and boards, shared materials per streaming cell and existing distance culling.
The houses are original survey-fitted modules in ward.py. They reuse the scanned
merchant furnishings and landscape assets documented above. The dated tile and
shutter diffuse scans below use [Poly Haven CC0](https://polyhaven.com/license).
Both 1K JPEG originals matched the provider's files API MD5 before import.

* [clay_roof_tiles_02](https://polyhaven.com/a/clay_roof_tiles_02) SHA256 227a062b38b170e02c27eaa513dae45dc8bc893a62cbd8d0c08e2c32b381fc25
* [wood_shutter](https://polyhaven.com/a/wood_shutter) SHA256 105782fbf53fe803c8ef781bb441f525b23c571a3bc688d208989d805bfaaeea

The workflow adds the same opt-in merchant street spawn to both QA builds with
street.py. The comparison uses the 0.9.0 renderer and the new district at
identical Medium settings. A timed swipe may end at different points, so use
the street-true and street-false pairs for exterior and interior comparisons.

## Thresholds and yards

[Android mobile geometry](https://developer.android.com/games/optimize/geometry)
and [texture guidance](https://developer.android.com/games/optimize/textures)
favor preserving silhouettes and sharing image data. Bake the path, soil
and occlusion weights into the existing RGB control maps at authoring time.
No new full-screen pass or extra shader sampler. This is static painted
contact lighting and timber vertex shading, not real-time indirect light.
Keep the stair collision plane unchanged. Split the lip of each tread
to make the edge readable in motion. Reuse the wood_shutter scan and
the documented Poly Haven meadow meshes under the previous visibility
budgets. Keep doorway shoulders clear. Compare identical Medium shop
cameras against 791d0c9 and inspect both stair recordings before rollout.

### Four-settlement rollout

The survey now selects Dyers Lane, Orchards, Ox Road and Mill. Preserve the
original thirteen shop variants. Use timber-supported shade roofs in the
orchards, stepped terraces and roof monitors on Ox Road, and high pitched
timber gables at the mill. All reuse the credited stone, shutter, plaster,
fabric and clay tile materials. No new render pass or increase in active
plant limits. The same Android geometry and texture guidance above applies.
Test both sides of 65 houses, with three walking lines per doorway. Keep
Watch and other unsurveyed or steeper sites on their previous foundation.
Use fixed Medium gallery views and a Mill stair swipe on both Android builds.

### Nine-region consolidation

Use the existing plaster, stone, shutter, clay and soil scans above. Fishers
has sheltered facades, the two dry districts use roof terraces, and the
high settlements have steep roofs and reinforced stone bases. Three Watch
approaches required grading the shared collision and mesh grid. The same
198 doorways must pass Threshold at three offsets, 49 samples each.
Following [Android texture channel packing](https://developer.android.com/games/optimize/textures)
and [geometry guidance](https://developer.android.com/games/optimize/geometry),
paint field furrows and quarry fans into the existing soil and light channels.
Use grid vertex tint for dampness and dry meadow patches. No new samplers,
crop colliders, increased vegetation slots or screen-space passes.
Street comparisons 1–3 are Orchards, Ox Road and Mill. View 4 is the live
loft replay. Views 5–11 show Bastion, Fishers, Quarry, Pass, Watch, Dyers
Lane and the orchard field. Both builds use the same QA camera script.

### Traveller and field mount

[Microsoft Rocketbox Adult 04](https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Avatars/Adults/Male_Adult_04), Microsoft 2020, MIT. The upstream LICENSE.md matched cast/Rocketbox.txt byte for byte. The same notice is included in mobile Notices.txt. Verified upstream tree blob IDs and SHA-256. Only the clothed mesh, skin weights and matching colour surfaces are used. No Rocketbox animations. Blender 4.3.2 fit via cast/fit04.py with animations disabled, mapped onto existing travel bind landmarks. The three colour textures are 2048 square WebP conversions (Pillow quality 91 method 6). The fitted skin has 8,684 triangles excluding equipment, 1.80 m bind height. Previous Adult 07 preserved. No face morph playback.

```
04bf2ad65a5a8b8c377b29df1ae2b9c6a97d87376ed647ded0abb4e91d57665d Male_Adult_04_facial.fbx
8dd7a0a1de383bd295f9f6f42b4ab484b2afa4ab920521a161bd18b18c3aae0f m006_body_color.tga
e889edd96192a396efec0bf0baed370fdff4a8d3b2efdc3809722eb19cd21941 m006_head_color.tga
3c5656dbad4872676c9469f6da09690c0e891148394165dda11b265cb2b014c0 m006_opacity_color.tga
```

equine.py uses the project's Mare skin, not a third-party animal scan. Original rest-shape displacement, coat variation and one continuous woven saddle panel replace overlapping layers. The previous 20-joint rig and three animal clips are retained. New wing panels, roof finial and split tail arc use the existing ferry materials. All are visual assets.

### Halo and Crest equipment

The Met's [Quoit (Chakra)](https://www.metmuseum.org/art/collection/search/30169) informs the gold accent palette and [Tabar catalogue entry](https://www.metmuseum.org/art/collection/search/30894) informs naming only. The latter has no public object image. No museum scans, inscriptions or religious text are reproduced. The enamel sun and scalloped fan motifs, action icons, offline noise transients, socket-local meshes and game-state timing are original. Halo, Orbit, Crest and Eclipse are newly baked variations of our game gestures with independent upper-body timing and sway. They share an existing hand socket. They are not motion capture or historical demonstrations.
