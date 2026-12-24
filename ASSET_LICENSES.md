# Asset record for The Nine Valleys

## Human mesh

[MakeHuman HM08 base.obj](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) explicitly declares its September 2020 CC0 release in its file header. Credit Data Collection AB, Joel Palmius and Jonas Hauquier. The source SHA-256 is checked in Tools/weave.py. The game contains adapted mesh data only. No MakeHuman program code or tools are included.

Rebuild using Python 3 and NumPy with python3 Tools/weave.py /path/to/base.obj from the project root. The generator selects the human head, hands, eyes and clothing topology, reshapes and colours it, builds layered cloth, headwrap, sash and armour, assigns joint weights and writes Guard.bytes and the clustered Scout.bytes. The custom nine-transform skeleton and procedural movement are in Carving.cs. No third-party motion clips.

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

Run Tools/weave.py with the same HM08 source and optional final argument 0, 1 or 2 for the warrior, forest scout and royal guard. The shared distance mesh is generated with option 0. Joint poses are animated with project-authored math. No external motion clips are bundled.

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
