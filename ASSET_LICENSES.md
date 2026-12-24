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
