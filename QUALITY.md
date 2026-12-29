# Internal acceptance log — full passage

The 0.11 fallback is 002dced. Keep this branch internal until integrated review.
[Android frame pacing](https://developer.android.com/games/sdk/frame-pacing) distinguishes submission from presentation. Compare SurfaceFlinger world-layer gaps and PSS at unchanged resolution, plus cold and moving region misses. Missing region frames count incomplete interior 3 × 3 neighborhoods, including warm-up. A missing neighbor can be outside the camera. A completed region can still lack separately streamed props. Never infer input-to-display latency from submission rate.
[Geometry](https://developer.android.com/games/optimize/geometry) and [textures](https://developer.android.com/games/optimize/textures) inform shared geometry, bounded residency and mipmapped material decisions.

| Feature | Audit and next verification |
|---|---|
| Procedural instancing — partial | ES3 duplicate prop groups up to 24 on High, trial on Medium. Check saved calls, trees, pop-in and missed regions in motion. Retain one adjacent warm strip with corner hysteresis, at most 12 terrain cells targeted. |
| PBR — partial | Packed material response on selected High surfaces. Compare dry/wet and fort inputs under identical lighting before widening coverage. |
| Planar reflection — pending | Projected water cues only. A mirrored camera would need clipping, visibility gating and measured offscreen cost. |
| Bloom — pending | Local prefiltered glow only. Compare selective emissive extraction and blur on High before accepting. |
| Volumetric light — pending | Distance fog only. No participating media integration. Budget an isolated High test first. |
| Grading — partial | Existing fixed shader tint. Require neutral bypass and identical-camera comparisons. |

No extra full-screen passes on Low or Medium. Compare movement separately from stationary cache hits. Emulator results cannot establish ARM GPU behavior.

Pending integrated review covers long-route exit coverage, landing terrain clearance, indoor boom and head framing, gait and action transitions, unarmed and carried gear, contextual variants, horse distribution, vegetation species and grass coverage, fort exploration, river and boats. Gate delivery on real Android interaction captures, collision and seeded matches, signing and ABI audit.

## Integrated internal pass

The x86 profile-only pairedRoute switch restores control movement and lens settings exclusively for district and orchard throughput comparisons. Street, traversal, stance and flight captures use the new lens. Never equate those different views to a renderer-only A/B.

The 4,099 surveyed trunk anchors remain unchanged. The mango-like rounded, banyan-like trailing-root and upright neem-like forms are art variants of the existing Poly Haven island tree derivative listed in Provenance.md. They are not botanical scans. Distant crown cards follow the same regional classification. Grass colony size and coverage share a spatial field. No new external assets.

Active slot toggles free hands, reserve slot swaps. Secondary actions are alternate animation curves over the pre-existing fictional clips except for the separate cast event. Their inventory costs and contact windows stay consistent. Back cases use the avatar heading and stance, without a simulated cloth or strap solver. Validate torso overlap during crouch and turning before sign-off.
