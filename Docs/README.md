# Highlands • Blender asset studies

These four offline renders use Blender 4.3 and Cycles. They show source meshes with a separate camera, light rig and simplified material setup. They do not show a running Android build, the Unity shader, gameplay animations or the HUD. JPEGs live outside Assets and are excluded from the game.

## Valley warrior, forest scout and royal guard

![Blender render of three character variants in a neutral pose](Wardrobe-Blender.jpg)

The camp button changes the locally saved outfit. The skinned mesh data supplies the character geometry and custom colours. This study uses a fixed pose with vertex colours. Equipment pickups and the game's weave shader are excluded.

## Kesar Fort

![Blender render of the fort and hall](Kesar-Blender.jpg)

A plunderable two-door hall sits alongside the closed buildings. The army camp, market and grove have their own building arrangements. The mobile canopy uses masked cards sampled from CC0 leaf geometry. Sparse crowns and some detached leaves remain visible.

## Copper Hill stepwell

![Blender render of the stepwell](Well-Blender.jpg)

Ten descending rings, four corner pillars and a pool occupy a square cut into the terrain. The simulation shares the step spacing with the generated mesh.

## Ford and riverside steps

![Blender render of the crossing](Ford-Blender.jpg)

The planks mark the crossing. Five bridges offer faster routes than wading. Water is a simple surface and the river follows a straight course.

## Reproduction

Run the host harness first to export the terrain triangles and UVs into the operating system's temporary directory. From the repository root run the commands below. On Windows set VALLEY_VIEW in the process environment before each invocation.

~~~sh
dotnet run --project Tests/Host/Host.csproj
blender -b -P Tools/GuardPreview.py
VALLEY_VIEW=Kesar blender -b -P Tools/FortPreview.py
VALLEY_VIEW=Well blender -b -P Tools/FortPreview.py
VALLEY_VIEW=Ford blender -b -P Tools/FortPreview.py
~~~
