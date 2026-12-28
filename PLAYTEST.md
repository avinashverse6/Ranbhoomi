# Valley slice acceptance notes

These are design references for an independent GLES game. Neither another game engine nor its source is bundled.

## Art and traversal

* The [Blender Studio bundle](https://mirror.blender.org/demo/asset-bundles/human-base-meshes/) is an authoring base. Inspect the fitted neck seam, brow occlusion and lip colour on-device at the camp camera. Check both character meshes and item pivots. See Provenance.md for the individual source checks.
* [Poly Haven](https://polyhaven.com/license) provides the three grass meshes. [Mesh LOD](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html) relates detail to screen coverage. Here distance and tier approximate it, with bounded nearby instances and sparse distant cover. Inspect the same Android route and compare SurfaceFlinger timing against the control.
* [Character grounding](https://docs.godotengine.org/en/stable/classes/class_characterbody3d.html) motivates limiting height changes per substep. Verify 99 through passages and both directions on the 27 galleries. Check the elevated remedy, the wall at the upper doorway, and vehicle exclusion.

## Controls and motion

* [Android multi-touch](https://developer.android.com/develop/ui/views/touch-and-input/gestures/multi) distinguishes stable pointer IDs from indices. Assign one owner to the active action, release on pointer-up or cancel and preserve independent look and movement. [Android accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps) recommends 48 dp. The game uses logical units, so physical target size needs device review.
* [Animation blending](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) describes filtering and one-shot fades. Keep leg tracks moving through upper-body clips. [Animation events](https://docs.unity3d.com/6000.0/Documentation/Manual/AnimationEventsOnImportedClips.html) inform separate wind-up and impact events. Apply feedback once per accepted action, cancel on swap, test the two spear actions separately and reject blocked targets.

## Arrival and physics

* [Path progress](https://docs.godotengine.org/en/stable/classes/class_pathfollow3d.html) informs the normalized route shared by the map marker and transport. Test early, late and automatic exits. Steer a descending canopy, find a clear landing, then enable ground controls. Verify all 80 units and a fresh flight after restart.
* [Fixed timestep](https://gafferongames.com/post/fix_your_timestep/) and [simulation substeps](https://box2d.org/documentation/md_simulation.html) motivate a bounded accumulator and short movement sweeps. Compare input under grouped frames with regular updates. Check acceleration and braking, jump apex and landing, slope rejection, reduced water speed, bridges, walls, trunks, furnishings and three mounts. Fictional projectiles use timed visual arcs and visibility checks.
* [Spring arm](https://docs.godotengine.org/en/stable/tutorials/3d/spring_arm.html) informs obstruction checks between character and camera. Inspect close indoor framing and recovery after exiting. Device thermal stability, touch comfort and true frame rate remain outside the software emulator test.

## Travel mesh and cold uploads

Apply the screen-coverage LOD principle above to the travel head only. Preserve full facial geometry at camp and on the High player. Check triangle area, normalized weights and scalp coverage in the rear camera. Stage the three meadow meshes and both projectile visuals before play to move their first upload out of traversal. Compare startup and travel separately, including the slowest upload. A staged upload can still stall the driver.

## Clothed rig experiment

[Microsoft's library](https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Avatars/Adults/Male_Adult_07) provides a clothed adult with three matched surfaces. The official [license](https://github.com/microsoft/Microsoft-Rocketbox/blob/master/LICENSE.md) requires the copyright and permission notice. Include it in Notices.txt. Following [Khronos skinning](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc#skins), use destination joint order and inverse binds. Fit the neutral mesh offline and fold facial weights into the head for this static expression. Check normalized weights, shoe contact, rear and portrait captures, and hand registration during motion. Compare the pinned previous checkpoint against the same traversal. Isolate actor and scenery costs on the emulator at constant resolution. Submission timings include driver waits and are distinct from presentation intervals.

### Cost correction

Low static probes on run 52204125134 measured 24.645 FPS with all layers, 58.38 with animated draws skipped, 29.409 with unskinned object draws skipped, 15.6 with cache reuse disabled. These are different workloads. Following the [Khronos skinning model](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc#skins), bake one Rest pose for unoccupied distant mounts, preserving source triangles, UVs and texture identities. Keep live skinning nearby and on all occupied mounts. Reject fully off-camera instances using padded bounds against the scene frustum. Verify paired movement, ride transitions, resumed gameplay, facial proportions and stationary geometry cost. Record probe results as emulator data only.

### Dyers Lane

[Poly Haven licence](https://polyhaven.com/license) and official files metadata for [modular fort](https://api.polyhaven.com/files/modular_fort_01), [cabinet](https://api.polyhaven.com/files/painted_wooden_cabinet) and [tree stump](https://api.polyhaven.com/files/tree_stump_01) checked before conversion. Use the gate and short returns only. Check that players and bots cross the aperture, collide with both piers and can still walk through all homes. Use shared surfaces and terrain occlusion from the same placements. Follow [Godot performance guidance](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/optimizing_3d_performance.rst) for spatial draw groups. Profile steady redraw separately from actual input motion and log simulation, render submission and upload timings independently. Compare the same district approach on both packages.

### Gate circulation and canopy coverage

The [GPU optimization guide](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/gpu_optimization.rst) explains alpha overdraw. The three foliage maps each have more than 70 percent of pixels below alpha 64. Preserve their UV scale, reduce empty raster area using padded silhouettes and verify source pixel coverage at bake time. Repeat both moving routes, keep the benchmark at full profile resolution, inspect the gate skyline, and separate forced redraw from cached rendering. Use a fresh emulator process for the final capture sequence following the prior emulator disconnect.

## Depth-first visibility experiment

Start from 53a0700. [Android geometry guidance](https://developer.android.com/games/optimize/geometry) and the [mobile GPU performance guide](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/gpu_optimization.rst) inform this test. Preserve exact submitted surfaces and camera resolution. Use opaque walls themselves as depth occluders so openings retain their actual shape. Submit opaque moving models before masked vegetation and terrain when rebuilding the view. Keep the stationary cache free of dynamic objects. Transform the eight-corner support bounds analytically only for rigid parts. Reject only fully outside bounds. Test source and candidate on identical district and orchard gestures, compare sharpness, windows, stairs and frame gaps. Record per-pass draw counts, upload and renderer timings. Software timings cannot identify physical GPU bottlenecks.

### Stair pose

Use the [grounding guidance](https://docs.godotengine.org/en/stable/classes/class_characterbody3d.html) and the existing survey gradient. The 3.2 m rise spans 4 m. Apply its tangent to the pose in render coordinates only while inside the stair lane. Test both orientations and ensure pooled draw records cannot reuse a preceding slope during flight.

The visibility trial (run 52246724493) cost 15.196 → 13.904 fps on the moving lane, with p95 rising from 142 to 200 ms on software GLES. Retain the original renderer with stair compensation. Test the armored cart with independent [touch pointer IDs](https://developer.android.com/develop/ui/views/touch-and-input/gestures/multi) so activation preserves steering. Use a short [Android confirmation tone](https://developer.android.com/reference/android/media/ToneGenerator) with visual feedback even if audio fails. Verify cooldown, obstruction, exit and independent shield/vest state.

After offline stability and art review, test private LAN rooms for 2–4 players on one Wi-Fi or hotspot, bot fill, local discovery or private address, host synchronization and graceful disconnects. Require simultaneous multi-client tests. No account, external service or paid hosting. This remains unimplemented.

## Submission experiment

[Android custom view guidance](https://developer.android.com/develop/ui/views/layout/custom-views/optimizing-view) recommends eliminating unnecessary invalidations. Keep down/up feedback immediate and coalesce drag repaint with the HUD clock. Preserve all input samples. Follow Khronos [vertex array binding](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glBindVertexArray.xml) and [subimage updates](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glTexSubImage2D.xml) to cache immutable attribute layouts per part and cap active-match texture strips at 512 KiB. Compare moving SurfaceFlinger distributions to 2e5d8bd, at unchanged resolution. GL thread CPU and wall times exclude swap and cannot measure GPU execution. Keep the earlier visibility test disabled.

## Cell and prop handoff

Khronos documents [context sharing](https://github.com/KhronosGroup/EGL-Registry/blob/main/sdk/docs/man/xhtml/eglCreateContext.html), [per-thread current state](https://github.com/KhronosGroup/EGL-Registry/blob/main/sdk/docs/man/xhtml/eglMakeCurrent.html) and [offscreen surfaces](https://github.com/KhronosGroup/EGL-Registry/blob/main/sdk/docs/man/xhtml/eglCreatePbufferSurface.html). Stage immutable buffers and textures for new cells and nearby props on the existing single loader. Finish writes there before publishing to the renderer. VAOs, reference counts and eviction stay render-owned. Fall back to bounded foreground strips on EGL setup failure. Remove blanket ride/pickup warming. Check foreground and worker time, tile residency, moving frame gaps and post-route PSS against the instrumented control. A background driver call can still compete for GPU time.

The initial worker completed each mesh synchronously. Run 52260201446 reduced PSS but raised district p95 from 146 to 200 ms. Use [producer fences](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glFenceSync.xml) and [zero-time polling](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glClientWaitSync.xml) for the next comparison. Flush only on the producer. Leave the previous frame drawable while the bounded queue waits for completion.

## Matched redraw and motion review
Use [Khronos depth invalidation](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glInvalidateFramebuffer.xml) only on the default framebuffer after the final actor pass. The cache keeps its depth. Compare forced redraw with depth retained, plain terrain shading, terrain omitted, actors omitted and a frozen HUD. All use the same profile camera at 450 lines. Omitting actors measures the whole animated pass. Bind-pose submission approximates skinning cost with changed silhouette. A frozen HUD measures repaint cost including layer updates, not isolated compositor GPU time.

[Animation transition timing](https://docs.unity3d.com/Manual/class-Transition.html) motivates fixed-duration crossfades sampled from a captured outgoing pose. Keep input and collision independent. Inspect movement video, stair contact and the four action clips. Retain full-resolution source materials and use baked world-space gradients for roof, limewash and canopy variation without adding samplers.

Run 52264916968 showed little difference when keeping depth (13.44 vs 13.58 FPS). Drop the hint. Freezing the HUD reached 15.75 FPS. Following Android's [custom view guidance](https://developer.android.com/develop/ui/views/layout/custom-views/optimizing-view), skip identical play overlays. Preserve full updates during movement, touch, danger, flight and transient effects, and recheck loot when it changes. Compare forced HUD repaints against this path in the same camera and run normal input tests separately. Probe 9 is frozen for diagnosis only.

## Distance and material study

[Android geometry guidance](https://developer.android.com/games/optimize/geometry) recommends significant LOD triangle savings with a silhouette check. Preserve the player, close Rocketbox outfit and action ranges, switch distant rivals using separate entry and exit distances, and share their existing skin weights and texture references. Reuse static placements through [indexed instancing](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glDrawElementsInstanced.xml) after per-object culling. Compare with separate draws at the same camera. Test an identical distant cast with each LOD option, outside simulation.

[Filament materials](https://google.github.io/filament/main/materials.html) distinguish perceptual roughness from metallic response. Use dielectric surface response for local stone and clay, measured against the unmodified shaded view. [Arm post-processing guidance](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/post-processing-effects-on-mobile-optimization-and-alternatives) supports local glow instead of an extra chain of framebuffer copies. Gate optional effects on actual view cost. Never duplicate a full scene for reflections on Low.

The optional High + surfaces setting packs authored roughness estimates in otherwise unused alpha of the five existing ground scans. A dielectric GGX highlight uses a fixed sun and the actual camera. This is an approximation over existing baked lighting. Water receives a grazing-angle sky tint with static ripples, without reflected geometry. Standard High, Medium and Low keep the original materials. Probes 14/15 compare ground; 16/17 compare river tint with enhanced terrain in both. Probes 12/13 use an open section of the actual map because the first district comparison hid the sample cast behind the gate.

Run 52282870023 saved 12 of 143 submissions with instancing at 800×450 but did not improve throughput. Restrict normal use to High where groups are larger. Probe 11 forces instancing on the same Low view. The distant crowd check draws 12 additional render-only rivals on open ground, leaving all gameplay logic unchanged. Offscreen actors are rejected before palette evaluation. Running poses interpolate every visible frame, including at distance.

Optional surface lighting now interpolates geometry terms from vertices, retaining a per-fragment roughness lobe and a mild neutral tint. Probe 18 holds a scripted visual phase of the localized pulse halo. It is separate from live action and cooldown tests. Reflecting sky colour and distance fog are inexpensive approximations. No mirrored scene, full-frame bloom, volumetric ray marching or screen-wide grading pass is enabled.

## Static cell transport
The 070b1fc bake had 1,682,024 vertices, 1,506,583 unique within their parts and 3,012,759 indices. Per-part maximum was 11,566. Follow [Android geometry guidance](https://developer.android.com/games/optimize/geometry) and [GLES normalized attribute rules](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glVertexAttribPointer.xml). Preserve full float positions and UVs, exact triangle order, bounds, material splits and collision. Validate every index, UNORM8 colour and SNORM16 normal in the offline bake. Measure against 070b1fc on identical routes. Compare a diagnostic flat-material traversal retaining terrain geometry and HUD with the same live scene. This isolates approximate texture and lighting cost, not device GPU time.
