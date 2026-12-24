# The Nine Valleys · Blender gallery

[0.5.1 GLES rendering and grip checks](AndroidRendering.md)

These Blender 4.3 studies use the project meshes. They show shape, costume and placement under preview lighting. Unity rendering, mobile animation and device performance remain unverified.

![Nilan, Tara and Reva](Portraits-Blender.jpg)

Nilan carries a cross-body bag over indigo with a short split hem. Tara wears a green travelling coat cut higher on one side and a braid. Reva wears grey hair up and a padded vest over a long rust tunic. They share a rig and underlying human topology. Facial detail, hair and clothing remain stylized. The designs are fictional.

| Character | Detailed triangles | Distant triangles |
|---|---:|---:|
| Nilan | 39,506 | 4,166 |
| Tara | 41,354 | 3,486 |
| Reva | 43,148 | 5,073 |

## Before and after

| [Highlands](https://github.com/avinashverse6/Ranbhoomi/tree/ff8cc274105a5a55543041db8b88bd024aa49b38/Docs) | Valley craft |
|---|---|
| ![Old clothing](Highlands/Wardrobe-Blender.jpg) | ![New clothing](Wardrobe-Blender.jpg) |
| ![Old Kesar](Highlands/Kesar-Blender.jpg) | ![Kesar and canopy](Kesar-Blender.jpg) |
| ![Old crossing](Highlands/Ford-Blender.jpg) | ![Pebble bank and crossing](Ford-Blender.jpg) |
| ![Old stepwell](Highlands/Well-Blender.jpg) | ![Stepwell and scrub](Well-Blender.jpg) |

## Inside a caravan hall

![Table, stool, basket, vessel and ladder](Hall-Blender.jpg)

The room uses a warm inspection light in Blender. The game shades props cheaply with their normals and diffuse maps. Furniture is decorative. The map previews use nearby placements from the host export without the game’s 36-object cap, simplified surface boundaries, static water and different shadows. The camera can see the edge of the exported districts. They exclude the HUD, actors, loot and fog.

## Reproduce from the repository root

Run these commands in sequence so the host finishes writing its temporary geometry before Blender reads it.

~~~sh
python3 Tests/SourceCheck.py
dotnet run --project Tests/Check.csproj
dotnet run --project Tests/Host/Host.csproj
blender -b --python-exit-code 1 -P Tools/GuardPreview.py
for view in Kesar Ford Well Hall
do
  VALLEY_VIEW=$view blender -b --python-exit-code 1 -P Tools/FortPreview.py
done
~~~

See the [asset register](../ASSET_LICENSES.md) for original sources and terms.
