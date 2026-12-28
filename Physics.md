# Offline movement acceptance

[Godot interpolation](https://docs.godotengine.org/en/stable/tutorials/physics/interpolation/physics_interpolation_introduction.html) describes the one-tick latency of blending previous and current transforms. Use the existing custom simulation at 60 Hz, retain fractional time, interpolate only presentation, reset on spawn, landing and mounting, and keep look input immediate. 0.8 rendered only the latest tick, used a 150 ms clamp and inferred gait from render-to-render samples.

[Unity controller principles](https://docs.unity3d.com/Manual/class-CharacterController.html) separate slope, step clearance and wall sliding. Retain the existing horizontal swept disc with bounded substeps and custom gallery heights. It is not a full 3D capsule. Test wall contacts, diagonal slide, flat stops, uphill motion, stair ascent and descent, mounted turns and controlled clear landings. Reject endpoint jumps above the per-step movement bound. Check body and camera visually at normal and reduced cadence. Foot locking requires pose data, not just collision assertions.

[Android pacing](https://developer.android.com/games/sdk/frame-pacing) distinguishes queueing, presentation and simulation. Keep Choreographer and latest-only submission. Test equal simulated durations at 5, 10, 15, 30, 60 and 120 callbacks per second. Cap catch-up debt at 250 ms and discard pause time, with no variable-size physics steps. This does not implement Swappy or certify device frame rates.

[Android geometry guidance](https://developer.android.com/games/optimize/geometry) informs shared textures and bounded details on the transport and nearby architecture. Preserve passage widths and avoid new ground-level barriers.

## Dyers Lane

The original door contact switched directly from terrain to a fixed slab.
Threshold.java samples all 26 entrances on three lateral lines at 5 cm spacing.
Require zero blocked samples with 28 cm radius and less than 4 cm vertical
change per sample. The replacement mesh and floor query share a 1.4 m
approach with tapered shoulders. The loft shadow uses its own horizontal
support plane rather than sampling the landscape one storey below. This
does not introduce individual foot IK or change the fixed-step clock.

## Support phase and presentation

[Unity root transforms](https://docs.unity3d.com/Manual/RootMotion.html)
and [Epic stride warping](https://dev.epicgames.com/documentation/en-us/unreal-engine/pose-warping-in-unreal-engine)
describe separating root movement from pose and matching animated stride to
locomotion. Keep the swept controller authoritative. Use accepted horizontal
distance each 60 Hz tick, retaining the support phase across changes in render
cadence and gait. Align the left mid-support keys at walk 11/40 and run 4/40.
Keep the existing cyclic displacement of 1.23 and 4.86 game metres.
Correct the loaded portion of the retargeted shoe trajectory at bake time,
taper corrections up the shin, and ease out before swing. Retain the existing
slope offsets. No per-frame IK solve.

The Android QA workflow inserts the same optional replay in both builds.
The probe combines skin weights for travel mesh vertices under 17 cm in bind
space and transforms their mean through the final blended palette and model
matrix. feet.py measures horizontal shoe displacement per metre of actor
travel for consecutive draws in the same loaded interval, excluding clip
crossfades. It measures draw poses, not screen presentation or toe pressure.
Review adjacent frames in the 960x540 recordings for discontinuities.
