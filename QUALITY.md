# Internal acceptance log — full passage

The 0.11 fallback is 002dced. Keep this branch internal until integrated review.
[Android frame pacing](https://developer.android.com/games/sdk/frame-pacing) distinguishes submission from presentation. Compare SurfaceFlinger world-layer gaps and PSS at unchanged resolution, plus cold and moving region misses. Missing region frames count incomplete interior 3 × 3 neighborhoods, including warm-up. A missing neighbor can be outside the camera. A completed region can still lack separately streamed props. Never infer input-to-display latency from submission rate.
[Geometry](https://developer.android.com/games/optimize/geometry) and [textures](https://developer.android.com/games/optimize/textures) inform shared geometry, bounded residency and mipmapped material decisions.

| Feature | Audit and next verification |
|---|---|
| Procedural instancing — partial | GLES3 repeated props group up to 24. High and Medium allow a manual bypass. Redraw 16.10 vs grouped 15.63 Hz in the 52539064857 Low override. No demonstrated software throughput win. |
| PBR — partial | High + surfaces selects sRGB transfer, terrain roughness and stone normal / occlusion / roughness. Dielectric only. The dry / wet diagnostic was 9.31 / 8.19 Hz. |
| Planar reflection — partial | Verified mirrored static opaque bridge render on Android emulator, quarter width and height. Scene clipping at the water plane. No reflected actors or foliage. |
| Bloom — verified on software HDR target | Bright extraction, horizontal and vertical blur, composite. HDR framebuffer confirmed. RGBA8 fallback pending direct test. |
| Volumetric light — partial | Eight-sample single scattering and depth-aware reconstruction on a quarter-scale target, without shadowed shafts. |
| Grading — verified on software | Optional tone curve and tint after linearization. No LUT. |


No extra full-screen passes on Low or Medium. Compare movement separately from stationary cache hits. Emulator results cannot establish ARM GPU behavior.

Pending integrated review covers long-route exit coverage, landing terrain clearance, indoor boom and head framing, gait and action transitions, unarmed and carried gear, contextual variants, horse distribution, vegetation species and grass coverage, fort exploration, river and boats. Gate delivery on real Android interaction captures, collision and seeded matches, signing and ABI audit.

## Integrated internal pass

The x86 profile-only pairedRoute switch restores control movement and lens settings exclusively for district and orchard throughput comparisons. Street, traversal, stance and flight captures use the new lens. Never equate those different views to a renderer-only A/B.

The 4,099 surveyed trunk anchors remain unchanged. The mango-like rounded, banyan-like trailing-root and upright neem-like forms are art variants of the existing Poly Haven island tree derivative listed in Provenance.md. They are not botanical scans. Distant crown cards follow the same regional classification. Grass colony size and coverage share a spatial field. No new external assets.

Active slot toggles free hands, reserve slot swaps. Secondary actions are alternate animation curves over the pre-existing fictional clips except for the separate cast event. Their inventory costs and contact windows stay consistent. Back cases use the avatar heading and stance, without a simulated cloth or strap solver. Validate torso overlap during crouch and turning before sign-off.
