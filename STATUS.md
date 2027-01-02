# Internal offline acceptance

Delivery held. Preserve the signed 0.11 fallback at 002dced and the LAN experiment separately.

## Phase 0

- 863c332 emulator run 52484930052 passed. Landing with 80 alive, upstairs, match and restart exercised. Compared with pinned 0.11, the stair capture now includes the head. The outdoor camera still shows much of the legs. The aerial horizon remains too foggy. The changed camera and pace confound throughput comparison.
- On that run SwANGLE district histogram p95 moved from 150 to 122 ms, orchard from 114 to 122 ms. Post-route PSS was 61,060 versus 64,129 KiB. The opt-in EGL timestamp benchmark reported 17.43 displays/s moving and 33.20 in the crowd scene. Physical performance unknown.
- visibility.py replays the 0.11 near list on surveyed placements. At a synthetic oscillating corner, 13 candidate strip changes became zero. In 41 town samples, 209 near candidates within 20 m were excluded. Neither is a count of missing GPU frames. Recheck after budget separation.
- The paired rail is an isolated camera diagnostic through the in-app benchmark. Six segments of six seconds each include relocation transients. The benchmark does not simulate a whole match. Compare present gaps separately from GL callbacks. Average the worst 1% of intervals before inversion. Strict p95 below 33 ms is more demanding than a 30 Hz schedule. Sample PSS once per segment to avoid per-frame binder work. Texture and geometry counters measure resident payload, excluding driver overhead, pending transfers, render targets and native heap. GPU queries and physical soak pending.
- Profile intents are emulator-only. The opt-in benchmark and report UI are available independently. Sources include [Android frame pacing](https://developer.android.com/games/sdk/frame-pacing), [EGL timestamps](https://registry.khronos.org/EGL/extensions/ANDROID/EGL_ANDROID_get_frame_timestamps.txt), [Android sharing](https://developer.android.com/training/sharing/send).

## Next gates

1. Measure per-category visibility, directional warm cells, memory pressure and context recovery. Check near overlays, distant cards and staged upload deadlines without reducing resolution.
2. Apply the six feature gates in QUALITY.md and retain only measured, compatible effects.
3. Validate gait, ground contacts, camera and controls in normal and low cadence replays.
4. Review landing coverage, action variants, gear overlap, full match, mounts and environmental interaction. Fort, river and boat work remains open.
5. Keep LAN isolated until offline acceptance. No assumptions about signing continuity. Compare the delivered package certificate before any upgrade trial. Never modify a private signing key.

## Phase 1 trial

- 4a37418 passed 52485964992, including the stow, draw and alternate input sequence. Post-orchard PSS rose from 57,178 to 64,844 KiB. The old and current signature fingerprints differ. An incompatible install must keep the prior app and data intact.
- 2554eaf collected all six segment summaries but the host received only part of the raw per-frame log. Its texture accounting also read dimensions after mip upload. Discard those payload counts. Preserve original byte capacities at decode and verify raw row count against the private report.
- Warm neighbours now consider velocity and look direction independently per axis, up to a 4x4 envelope at corners. Trim events suspend extra residency. The regular draw grid stays 3x3. A working set guard limits speculation only. No hard process memory limit is inferred.
- Tree and bush reserves preserve the former nearest-list guarantee. The policy replay counts exclusions per sample within 20 m: Dyers 209 to 61, Orchard 21 to zero. These are candidate-list measures, not proof of visible pop-in removal.

### Control and regression evidence

Run 52493139139 passed including 60 seeded matches, Android stairs, 80 alive at touchdown, alternate action, slot, vehicle, restart and incompatible upgrade with saved preference intact. The exact control artifact matches the signed 0.11 file. Never distribute this as an in-place update.

The measured texture payload alone reached 238,202,492 bytes in the control. Counting all shared textures towards the previous 128 MiB guard disabled predicted loading. The revised trial counts incremental terrain geometry and per-cell masks, permits one speculative request at a time below 6 MiB and requires actual nonzero warm residency in the Android trace. One request can overshoot the soft limit. Recheck device heap pressure separately from virtualized PSS.

## Phase 1 producer synchronization experiment

Control 12c339b already includes the six-segment rail. Use its unmodified benchmark for this comparison. Its previous 723-row trace showed 24 resource-integration intervals over 8 ms, p99 36.302 ms, longest 69.663 ms. These include fence handling and scheduler time. They are not GPU execution times.

Move completion checks to the producing GL context before queue publication. Handle timeout or failed synchronization without rendering incomplete storage. Test a forced local path on a remote district with bounded 128 KiB texture rows and 256 KiB cell-buffer transfers per call. The 2.2 ms budget is cooperative, not a driver latency guarantee. [Khronos client sync reference](https://github.com/KhronosGroup/OpenGL-Refpages/blob/main/es3.0/glClientWaitSync.xml).

Signing continuity remains blocked. The 0.11 build generated a job-local test key and retained only the signed APK, checksum and evidence. No signing secret was referenced by the signing step. The original runner was a [fresh hosted VM](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners). No matching authorized keystore was found in the project workspace. A clean install on a disposable AVD cannot demonstrate upgrade compatibility.

Run 52506040080 on fcf56f9 eliminated observed integration spikes over 8 ms (24 to zero) but chunk p95 grew from 685 to 1,091 ms and the AVD disconnected during later preset tests. Treat as incomplete. Overlap one terrain decode with producer synchronization under a two-ticket semaphore. Restart only the disposable AVD after both paired routes and before the isolated preset sweep to prevent one long compositor session from invalidating all subsequent probes. This is not a continuous stability test.

### Internal results — 64513a9

Run [52508870064](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52508870064) passed on software GLES. Control 12c339b and trial share the same camera rail and settings. No physical phone inference.

| Control → trial | Present rate /s | p95 gap ms | p99 gap ms |
|---|---:|---:|---:|
| Town | 15.07 → 14.88 | 133.72 → 153.79 | 166.94 → 202.92 |
| Orchard | 14.79 → 14.36 | 110.60 → 148.47 | 168.51 → 214.36 |
| Field | 23.14 → 23.24 | 85.30 → 83.91 | 93.26 → 92.72 |
| Pass | 15.55 → 15.47 | 129.16 → 130.51 | 162.29 → 175.85 |
| River | 27.77 → 28.29 | 70.70 → 70.65 | 89.18 → 82.61 |
| Crowd | 25.57 → 25.42 | 57.84 → 63.54 | 65.16 → 111.86 |

Resource integration p99 fell from 57.581 to 0.170 ms, with 27/730 versus 0/726 intervals above 8 ms. Chunk p95 fell from 787.849 to 666.694 ms across 55 versus 49 frames reporting a residency event. Those rows are per-frame maxima and cannot count all individual chunks. Highest sampled rail PSS rose from 76,635 to 86,551 KiB. Town texture and geometry peaks stayed at 246,154,192 and 17,615,874 bytes. Forced local uploads, three and seven warm cells, landing with 80 alive, stairs, actions, rides, restart, 60 matches and package checks passed. The disposable AVD rejected the cross-certificate update and retained the setting.

**Decision:** keep 12c339b as presentation fallback. The transfer experiment solves one measured stall source but fails the whole-frame acceptance gate. Next correlate producer bursts, full render wall time and EGL timestamps at town/forest transitions. Check pacing of speculative work separately from mandatory residency. GPU timer coverage, 30-minute physical soak, compressed texture comparison, six graphics gates, animation/gear contact, watercraft and later LAN verification remain open. No release.

## Whole-frame investigation

In 52508870064, town mean GL-thread CPU fell from 7.72 to 6.77 ms at similar draw counts while p95 presentation gaps rose from 134 to 154 ms. CPU upload time alone cannot explain presentation. Separate submission wall time, callback-to-display delay and gaps with and without a new resident cell. These are overlapping latency measures, not isolated GPU time.

Trial against 64513a9 uses front-to-back [Android geometry guidance](https://developer.android.com/games/optimize/geometry). Submit the opaque player parts first only on moving views, preserving the transparent pass and stationary background cache. Specialize opaque skin materials without alpha discard. Keep both camera paths and all resolution presets.

## River movement

The new 1,148-triangle timber ferry uses original geometry and the existing credited wood material. It shares one mesh and adds no unique texture. Twenty-four moorings are selected from the actual wet mask. The hull sweeps the bow, centre and stern across bounded movement subdivisions. Existing bridge clearances are closed to boats. Steering acceleration and drift use the fixed simulation tick. Water motion is a small visual heave and roll, not hydrodynamic simulation. See [fixed-step interpolation](https://docs.godotengine.org/en/stable/tutorials/physics/interpolation/physics_interpolation_introduction.html). River.java checks boarding, movement, obstacle rejection and wading exits at every mooring. Android coverage adds the fourth vehicle through the existing diagnostic entry. No LAN changes.

## Opt-in High optics trial

High + surfaces exposes four independent switches. Low and Medium skip all auxiliary targets. Full-size world colour and depth feed quarter-width, quarter-height buffers. This trial deliberately disables background reuse during post-processing to avoid stale depth. A memory trim suspends the passes. Startup logs logical target bytes, excluding driver overhead. See [Khronos float render targets](https://registry.khronos.org/OpenGL/extensions/EXT/EXT_color_buffer_float.txt) and [framebuffer attachment](https://registry.khronos.org/OpenGL-Refpages/es3.0/html/glFramebufferTexture2D.xhtml).

1. Medium and High allow grouped prop submission to be bypassed. This does not convert all foliage to instances.
2. High uses dielectric stone normal, AO and roughness channels, with an explicit sRGB transfer at lighting. Terrain materials blend in texture space before conversion. No general metalness map or fully linear composition.
3. Mirror uses a reflected camera for streamed opaque static objects above the water plane near wet cells. Excludes dynamic characters, vegetation and terrain. Projected water remains the fallback.
4. Bloom extracts highlights and uses a separable blur. RGBA16F requires extension and framebuffer support, with a bounded RGBA8 fallback.
5. Mist integrates eight scattering samples to scene depth, with depth-weighted reconstruction. No shadow map or dynamic occluder shadows.
6. Grade uses a tone curve with separate highlight and shadow tints. Other passes bypass this curve unless selected.

Check the matched bridge captures and layer statistics before acceptance. Physical target precision, frame times, sustained memory and device-specific fallback remain unverified.

The first Android paired pass (52534218764) succeeded. On software GLES, town presentation went from 14.96 to 15.83 Hz and p95 from 134.36 to 117.32 ms. The separate movement histogram was effectively flat (13.657 vs 13.707 Hz). Callback-to-presentation p95 remained 190.40 ms with render integration p99 at 0.084 ms. Background cell completion p99 was 1205.63 ms. Early opaque geometry cannot solve long queue delays or cold reads alone.

## Character, touch and Bastion acceptance

- On the 30-key travel jump, the lower shoe ranged from −60 to +156 mm relative to an already airborne origin. Remove the duplicate vertical displacement offline while retaining articulated motion. Fixed-tick vertical travel stays unchanged. Reserve the last fifth of the clip for a 150 ms contact recovery. Both legs return to locomotion when moving. Test lower-shoe height and jump phase progression separately from subjective motion. Acknowledged limits include matrix blending during transitions and approximate slope contact.
- Use the same two blended spine transforms as the skinned pack for inactive item attachment instead of translating and rotating an independent world-space placeholder. Hold camera relief briefly through consecutive fictional actions. Review the bow profile and stowed case in motion for intersections.
- Controls & display → Move controls supports drag, mirror via handedness, group resizing, persistence and reset. The seven contextual control positions are shared between draw and hit testing. Keep clear of the pickup prompt and map. See [Android multi-touch](https://developer.android.com/develop/ui/views/touch-and-input/gestures/multi).
- Three original overhead vaults fitted to surveyed Bastion piers share existing sandstone and add 5,292 static triangles across three terrain cells. Test nine lanes of 260 steps through each gate with the match collision query. This verifies approach corridors only.

## Android observations and follow-up

- 52534952818 passed. Paired moving histograms were 12.519 and 13.028 Hz, p95 both in the 200 ms bin. All six mean route rates improved modestly. Orchard and crowd p95 worsened. The fourth ride was visible afloat with a wading exit. No validation of actual buoyancy.
- 52539064857 passed. At 1280 × 640 the High bridge test reported 14.676 Hz with no additional effects. Mirror 7.887, glow 7.015, mist 6.760, grade 8.563 and combined 5.316 Hz. HDR logical attachments totalled 11,264,000 bytes. Matched captures show the reflected span, broader emissive edge, haze and tone changes. Keep these features opt-in. Neither time histogram nor EGL timestamp is a GPU counter.
- The follow-up omits all full-screen passes for mirror alone and allocates only selected effect targets. A single original periodic wave texture supplies surface variation at all presets. Its 256-square RGBA8 mip chain occupies 349,524 logical bytes when resident. No geometry changes to shores or bridge clearance. Low / Medium have no reflection or atmospheric targets.
- Acceptance remains open. Outstanding items include physical timing and thermal soak, cold visibility, full metallic PBR coverage, animated foliage transition quality, action pose review, durable approved signing and a later separate LAN milestone. No upgrade of a 0.11 installation is authorized or supported by a mismatched certificate.

The Android e69d4cf run passed layout drag, jump, crouch and stand taps. The first approach to Bastion was too steep to inspect the new vault from outside. Reframe both diagnostic cameras on the shallower southern entrance. The stowed item now clears the head but its upper edge appeared detached from the bag. Add visible leather loops and bring the case closer to the pack. The additional water trial checks both full precision and a forced RGBA8 fallback, retaining the same view and resolution.

## Internal Android evidence and socket correction

[322000c CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52555699050) passed. Software emulator moving layer 14.353 → 14.359 Hz against 64513a9. Town p95 126.26 → 137.14 ms, orchard 136.22 → 130.20, river 57.45 → 58.96. Integration p99 0.090 ms, chunk event p99 812.484 ms. Peak sampled rail PSS 83,787 → 77,133 KiB. No demonstrated moving throughput improvement. At 1280 × 640, bridge 15.55 Hz, isolated mirror 14.53 Hz (409,600 target bytes), bloom 7.74, mist 8.13, grade 9.87, combined 6.42, forced RGBA8 7.92. Leave extra passes off by default. Matched captures show the southern entrance vault, ferry, visible straps and water highlights. Update compatibility still blocked by the unavailable original runner key.

The old animated prop pointed across the body. Rebuild its visual socket from the Cord hand ring and Arc pose for both characters and both variants. The same textured mesh continues into the transient effect. Offline contact checks sample 50 frames and 49 midpoints per clip and tier. Maximum anchor error below 0.000001 scene units. This does not measure screen-space motion during release or certify physical performance.

## Temporary terrain and timing trial

Pinned control 17b6852. Use the surveyed 501 × 501 height grid to cover unready cells, without holding a second detailed world. Compact RGBA8 payload 1,004,004 bytes. The vertex shader recreates the same triangle indices and signed centimetre height samples, with a simplified shore and path blend. Only missing cells intersecting conservative bounds submit this mesh. The coverTest capture deliberately withholds one resident cell on the emulator to expose what is missing. Buildings and foliage can still appear later. Count near cover submissions separately from incomplete regions. Prioritize actual missing neighbours by predicted location, instead of west-to-east iteration.

Only the opt-in benchmark attempts [EXT_disjoint_timer_query](https://registry.khronos.org/OpenGL/extensions/EXT/EXT_disjoint_timer_query.txt). Check elapsed counter bits, poll a 12-entry ring asynchronously, reject outstanding intervals on disjoint status, keep zero for unknown samples. Timing covers scene commands, excluding the upload stage and Android compositor. Compare EGL display gaps independently. No raw GPU counters are implied by software renderer measurements.

[17b6852 Android control](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52589255268) failed during the map tap. The captured frame showed a valid defeat at 36 seconds. An extra wait for the 21-second recording let a rival finish the match. Open the map before draining the recorder. If the match has already ended, use the visible Play again action and assert its clean round state before testing map, pause and the subsequent restart. Restrict ADB to the disposable emulator serial and verify its emulator property on every boot. Do not use this harness on a physical device.

## Coverage observations and simulation grid

[Android run 52590335035](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52590335035) passed, including two tiers of baked prop contacts, drop, layout changes, stairs, four rides, restart and rejected update with the saved setting intact. The action movie shows the prop leaving the hand. Its thin silhouette can still overlap a very close rival. A forced missing cell now shows textured terrain instead of sky, but its buildings remain absent until resident.

| Software EGL, 17b6852 → c86584f | Mean Hz | p95 gap ms | Incomplete frames / total | Last incomplete s |
|---|---:|---:|---:|---:|
| Town | 17.02 → 16.85 | 138.07 → 142.62 | 0 / 100 | — |
| Orchard | 16.07 → 16.01 | 139.48 → 139.67 | 16 / 95 | 1.07 |
| Field | 26.18 → 26.10 | 72.78 → 75.59 | 10 / 156 | .37 |
| Pass | 18.11 → 17.37 | 112.10 → 117.62 | 13 / 104 | .81 |
| River | 31.27 → 30.91 | 64.57 → 61.48 | 11 / 184 | .44 |
| Crowd | 29.73 → 30.30 | 60.51 → 65.55 | 8 / 180 | .37 |

Every incomplete region on this rail occurred within 1.07 s of a discontinuous relocation. No proof of sustained ordinary traversal holes is available from this route. No valid GPU samples. Separate moving histogram 15.299 → 15.268 Hz. PSS maxima sampled during the rail 78,422 → 87,527 KiB. Chunk p99 757.40 → 991.96 ms. The terrain cover is a continuity tradeoff with additional cold cost. No frame rate gain claimed.

The simulation now indexes the large loot list by 32 × 32 buckets with lazy extension and relocation invalidation. Stable tie ordering preserves original seeded outcomes. Compare 12,000 reference queries and growth / moved items in Buckets. This is an item index only. Rival targeting retains distance-scaled updates and the bounded participant array. Host simulation time is separate from rendering performance.

## Internal acceptance at 442bb6e (no delivery)

[Run 52605828725](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52605828725) passed, including the separate disposable emulator upgrade probe. Same game code as 84edc95, whose emulator restarted during the last upgrade check. Preview artifact 18182836793 includes action-3.mp4, coverTest, street pairs and ride-3. The virtual arrow is visible leaving the animated socket. Nearby rival silhouettes can still overlap the effect. The cover test has ground but misses entrance geometry until streamed. The skiff reads small. These are actual Android software captures.

Matched 17b control → checkpoint, six-second segments, Android x86_64 software rendering, times in ms. Low 1% uses inverse mean worst percentile interval.

| Area | Hz | Low 1% Hz | p50 | p95 | p99 | >50 count |
|---|---|---|---|---|---|---|
| Town |16.83→17.45|6.27→5.66|52.62→51.58|141.56→128.95|159.46→162.88|53→55|
| Orchard |16.37→15.93|4.85→3.94|57.43→59.09|137.89→133.77|206.02→253.50|60→64|
| Field |26.21→26.16|10.60→11.31|34.96→35.81|77.92→77.06|94.29→87.59|34→38|
| Pass |18.22→17.53|6.55→7.39|51.47→54.27|121→118.75|151.91→132.73|59→64|
| River |30.92→31.76|10.90→12.75|29.76→29.53|61.05→63.65|73.35→74.50|28→33|
| Crowd |31.03→30.60|11.36→11.17|30.74→30.83|57.22→58.50|80.59→82.86|31→41|

Sampled max PSS 107392→92117 KiB, chunk p99 1037→657 ms, integration p99 0.096→0.155 ms (zero over 8 ms). Last incomplete at 0.977 s after relocation. Separate moving histogram 15.671→14.91 Hz, p95 138→146 ms. Previous paired moving run 16.877→17.328 Hz, p95 118→130. No reliable throughput gain. Preserve earlier control. Next isolate orchard cold visibility using the recorded timings and test on physical GPU before accepting performance.

Verified 12,000 spatial lookup comparisons, 60 seeded 80-person outcomes (25 wins, 35 losses, 1783 bot eliminations), Android traversal, rides, interaction and restart. Original delivered certificate 2f959ea37a6bdc7dc15f4bd3bbc031e8570c2188beedda233fc9af570f8228b8 differs from f5968c2f64f0e72ed6099397974f1f9b4e24382c67ef5f173b274049870d3be1. Android rejected replacement and retained the preference. Original runner key unavailable. Block distribution pending authorized signing plan. No device data change.

Open gates include physical sustained pacing and 30-minute stability, ARM memory pressure, remaining building pop-in, tree LOD transitions, compressed texture variants, full material coverage, foot contacts and carried gear clearance through all stances. LAN remains separate until offline acceptance.

## Missing-cell continuity trial 4fe1fb7 — internal only

[Android run 52618050813](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52618050813) passed. Control is now the exact 442bb6e checkpoint. Preserve it as preferred fallback. The loader previously had terrain elevation only when a tile was absent. Reuse its missing tile list and resident atlases for original architectural faces, fort masonry and 3 textured quads per crown. 496 indexed ranges occupy 5,969,650 bytes on disk, shaded only for absent cells. No collision changes. This bridges the wait without speeding decode.

Compare 442bb6e artifact 18182836793 coverTest.png with 18188905454 coverTest.png and redraw.png. At the same forced gap the previously invisible stone wall is present. Trim, banners, small props and detailed ground still change on arrival. The first draft skipped the separate fort material. The indoor recording was isolated after a prior AVD restart. The final run passed 60 seeded matches (25 wins, 35 losses), controls, traversal, rides and restart. The emulator retained the preference after rejecting the mismatched signature. No upgrade route yet.

Same-run Android software diagnostics, control → trial

- Moving SurfaceFlinger histogram 10.772 → 11.332 Hz, p50/95/99 bins 86/142/200 → 86/146/250 ms.
- Town presented 12.26 → 13.12 Hz, p95 185.20 → 153.43 ms. Orchard 11.79 → 11.79 Hz, p95 187.62 → 147.50 ms.
- Sampled maximum PSS 85,254 → 83,292 KiB. Integration p99 0.079 → 0.146 ms, one >8 ms in each. Chunk p99 1,022 → 1,243 ms over 50/51 events, effectively the maximum. Last incomplete orchard cell 1.247 → 1.531 s after the cut.
- Do not accept as a speed improvement. Check whether cold fallback draws delay worker progress on physical GPU. Next compare narrower visibility ranges for proxy parts and instrument queue vs transfer waits. No proof that every crown transition is seamless. Full material coverage, motion overlap, phone pacing, soak and signing remain open. LAN isolated.

## Bounded proxy trial 02fd54b — experimental only

[Run 52624389900](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52624389900) passed the full regression including 60 seeded outcomes (25 wins, 35 losses, 1783 bot eliminations). Keep **442bb6e** preferred. Both experiments remain recoverable. No update compatibility, physical timing or distribution claim.

An XZ bounds test exempts any proxy intersecting the 47 m near band. The same forced-gap entrance remains visible in coverTest.png (artifacts 18188905454 and 18188833996). Normal assets, resolution, retention and upload policy unchanged. The diagnostic rail skipped 51 otherwise visible temporary draws and submitted 117 (47,420 triangles). The movement sample submitted zero proxy draws, also consistent with zero partial region intervals in 4fe1fb7. Proxy raster cannot explain those movement tails directly.

Paired 442bb6e → trial, software Android only. Movement 16.129 → 14.531 Hz, histogram p50/95/99 58/130/200 → 58/200/200 ms. Maximum sampled PSS 92,679 → 92,720 KiB. Chunk p95 703.832 → 658.348 ms but p99 746.955 → 788.796 ms (maxima of 48 and 45 frame samples). Orchard last incomplete 0.964 → 0.956 s. No reliable improvement. Do not compare absolute speeds across runners.

Across 80 individual numeric tile requests logged in Dhara-rail.txt including startup, median request to ready was 258.895 ms and ready to integration 14.535 ms. Slowest combined request split 881.521 / 20.446 ms. Ready includes executor and slot waits, decoding, staging and any fence wait. It is not a GPU duration. Next split those stages and measure obsolete speculative requests after relocation before changing concurrency or upload budgets. Keep the earlier material, animation, signing and physical acceptance gates.

## Cell preparation diagnostic 2f6877f — no runtime policy change

[Run 52629727331](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52629727331), preview 18191474960. Full CI **failed** after the rail and 60 seeded matches passed. Android screenrecord PID 2047 crashed in stagefright MPEG4Writer (exit 139). No successful end-to-end verdict. Retain 442bb6e.

Repeat on Dhara-rail.txt from smoke.sh. CELL_SPLIT has tile number then eight wall-clock durations in microseconds. Only numeric IDs. Geometry is baked offline. Mesh time includes runtime parsing and direct buffer packing after subtracting texture IO/decode/copy. Queue time includes scheduling delay. Staging includes bind and logging, fence includes wait and completion housekeeping. These are elapsed times, not GPU counters.

| Stage | Median ms | Share of summed request latency |
|---|---:|---:|
| Executor dispatch |83.895|58.1%|
| Permit and dispatch handoff |0.009|7.4%|
| Read packed asset |1.610|1.3%|
| Texture read/decode/copy |6.531|4.5%|
| Parse and pack |0.160|0.2%|
| Transfer executor queue |5.946|10.4%|
| Bind and stage |43.185|14.3%|
| Fence completion |3.907|3.9%|

Median sum 238.345 ms across 80 requests versus previous unpartitioned 258.895 ms. Different runs, no speed claim. Medians do not add. For 71 records with nonzero fence, median total 220.138 ms and dispatch still leads at 45.8% of summed latency. The other nine include startup on the shared IO path.

~~~python
import re, statistics
s = open("Dhara-rail.txt").read()
rows = [list(map(int, x.split())) for x in re.findall(r"CELL_SPLIT \d+ ([0-9 ]+)", s)]
assert rows and all(len(r)==8 and min(r)>=0 for r in rows)
for column in zip(*rows):
    print(statistics.median(column)/1000, sum(column)/sum(map(sum, rows)))
print(statistics.median(map(sum, rows))/1000)
~~~

Next isolate head-of-line blocking in the single decoder waiting on two permits held through transfer. Instrument demand versus speculative queue age and obsolete work at dispatch. Test current-cell priority with bounded staging and generation-safe cancellation before increasing worker count. Changing concurrency without that evidence risks more retained native memory and slower presentation. Restore recorder validation in a fresh emulator. No signing or delivery changes.

## Prefetch causality check a70a70a

[Run 52639467935](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52639467935) passed, artifact 18197280054. CELL_REQUEST logs the sole in-flight optional cell on admission, cleared at integration. Among 61 demand and 19 warm requests on Dhara-rail.txt, zero demand admissions overlapped a warm request. Dhara-route.txt had nine demand and six warm, also zero overlap. Rail median dispatch for demand 181.4 ms versus 0.30 ms for optional work. Nine-cell demand bursts follow diagnostic jumps. No justification here for speculative cancellation or extra threads. This does not detect subsequent promotion of a warming cell to the required set. The capture harness retries once only when exit 139 has screenrecord crash evidence and game process survives.

442bb6e → diagnostic, paired software moving histogram 17.577 → 17.498 Hz, p95 122 → 122 ms, p99 142 → 146 ms, rail chunk p99 721 → 821 ms. Sampled max PSS 90,009 → 84,188 KiB. Keep preferred fallback.

## Optional facade material experiment

Five shared 256-square packed maps, nine levels each. Existing licensed albedo luminance provides estimated normals, cavity and roughness. High surfaces only, same texture unit as fort, no extra draw pass. These are artistic estimates and all five surfaces are dielectric. Compare oldFacade and wetLand using probe 15 with only the facade branch changed. See [glTF material model](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#materials) for linear parameter vs color treatment. No claim of full material coverage.

## Integrated internal checkpoint d7feac6

[Android run 52652118959](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52652118959) passed. Preview artifact 18200708497 contains low-step-{true,false}.png and .txt, four action movies, traversal and loft replays, and the toggle pairs below. The earlier emulator rebooted after the second foot recording. Both packages now start their video fixtures on equally fresh emulator boots. Replay outcome 25 wins, 35 losses, 1783 bot eliminations. No release. Signed APK as installed in emulator 156,844,256 bytes, no claim about total app storage. Original certificate mismatch remains.

### Retain the low walk correction independently

The moving crouch used 44% of ordinary walk while advancing full distance. A 41-frame offline clip preserves crouched upper body, recovers horizontal shoe travel through the lower leg, and normalizes floor contact per frame. No simulation speed change. Both skinned meshes pass loop and support bounds. The paired emulator replay compares the previous blend (oldLow true) with LowWalk. Run feet.py on the two low-step logs. Median horizontal contact drift fell from 55.91 cm/m (65 pairs) to 0.50 (75 pairs) on the scripted straight section. This samples the transformed means of shoe vertices at full clip blend, excluding turns, transitions and airborne poses. The shoulder camera crops the feet. The metric does not prove mesh clearance on stairs. Both stills show the torso and pack. Verify low stance turns and seams before general signoff.

### Six graphics controls, measured separately

API 30 software surface histograms, stationary redraws only. Refer to named PNGs in the artifact. No arithmetic comparison to a phone GPU. Optics and enhanced surfaces remain optional.

| Control | Reference → enabled, Hz | Assessment |
|---|---|---|
| Repeated props | redraw 18.059 → instanced 17.987 | Grouping implemented, no reliable throughput win. Not all plants are instanced. |
| Materials | dryLand 10.146 → oldFacade 9.45 → wetLand 9.38 | Partial. High dielectric surfaces and five new relief maps, 1,747,660 bytes total. Facade response subtle. No measured metal channels. |
| Planar water | skyWater 15.63 → mirror 14.286 | Static mirrored scene, no actors or cutouts. |
| Emissive bloom | skyWater → glow 7.668 | Bright pass and blur, expensive on software. |
| Atmospheric light | skyWater → mist 7.838 | Depth-aware reduced-resolution approximation, no dynamic shadow shafts. |
| Grading | skyWater → grade 9.719 | Tone and color curve. No LUT. |

Combined 6.246 Hz and forced lower precision fallback 7.664. Keep off by default. [Earlier High comparison](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52644737966) artifact 18198193233 showed oldFacade 8.168 → wetLand 7.868. In that run HDR combined targets used 11,264,000 bytes versus 7,577,600 in the forced fallback. Individual timing differences are not isolated GPU costs.

### Performance gate still open

Matched against 442bb6e, moving histograms in the two latest passing runs went 12.979 → 13.031 and 15.795 → 14.231 Hz. Corresponding p95 gaps 138 → 150 and 142 → 200 ms. Chunk p99 798 → 1233 and 965 → 919 ms, sampled rail max PSS 83,190 → 89,241 and 82,221 → 87,499 KiB. Different runners, no consistent performance gain. Both repeated the zero warm overlap result on the rail. No prefetch cancellation change. Preserve 442bb6e as performance fallback. Next test cold demand burst size and slot occupancy independently of High graphics, retain the gait fix, and assess resident proxy cost on physical hardware when available. Physical frame targets, ARM soak, all-stance contact and vegetation transitions remain open. LAN stays isolated. Signing plan requires approval before a durable install.

## VERIFIED — 5d06ae1 long Android run

[52657680826](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52657680826), preview 18205467840. Disposable x86_64 Android software emulator from normal Main entry without profile extras. 1,802 seconds, one PID, 10 launches into matches, 10 auto landings, nine result screens, 348 MOVE_OK events. No Android app crash or ANR entry found. Fifteen periodic dumps sampled 63,231–70,283 KiB PSS. Captures soak-0 through soak-1680 show repeated coastal landings with the scripted forward input. This is an endurance check, not full-map coverage or an ARM test. To rerun, include [soak] in a test commit message.

Near plant and tree overlays now have bounded screen-door transitions, with at most five outgoing details. Existing survey silhouettes remain underneath. Fort masonry in a missing cell follows frustum and fog rather than the 47 m prop cutoff. Rail log 690 transition draws and 111 proxy draws. Normal moving log 44 transition draws and zero proxy draws. Cover test still shows the stone entrance. Trim and material transitions remain visible. Software control → experiment movement 15.96 → 14.82 Hz, histogram p95 138 → 200 ms, p99 both 200. Rail chunk p99 820 → 1055 ms. No performance promotion. Keep 442bb6e.

## Map selection experiment

In flight the existing chart marker now chooses a glide destination. The player still chooses jump timing. Steering cancels guidance. The path advances continuously and uses the original clear landing search. No pin retains unassisted behavior. Host tests cover all nine regions from three exit phases, maximum landing adjustment 1.50 m on those site samples. Android touch replay pending. Not every chart point is safe land.

## Integrated internal acceptance — 82aa559

### VERIFIED

- [Android run 52671784726](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52671784726) passed. Preview artifact 18208349804. Prior 286211d run incorrectly recognized a previous process's touchdown. Reject that observation. The corrected script scopes events to the live PID and requires a single measured arrival within 28 m. In pin-events.txt the same PID 5695 selected a chart destination, opened the canopy and landed 1.456 m from the marker with 80 alive. Reviewed pin-map, pin-air, pin-land, four ride views, layout and reset. The separate unassisted glide also landed. Host runs passed 27 ordinary and 27 guided arrivals, cancellation, 49 clear pasture horses, 24 moorings, three fort gates, 99 houses, 198 threshold and 216 gallery traversals, 54 cadence cases and 60 complete seeded matches (25 wins / 35 losses). Crouch contact drift replay 55.89 → 0.50 cm/m, 39 and 51 contact pairs.
- Long emulator check at 5d06ae1 ran 1,802 seconds in one process. It predates chart guidance. The last build exercised chart selection separately. The normal player can still jump without placing a marker and steer manually. A direction input cancels automatic guidance. The natural boundary and clear-ground search take precedence over the marker.
- Paired movement observations versus 442bb6e on software graphics. [52667056097](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52667056097) before PID test fix 17.241 → 17.544 Hz, p95 122 → 130 ms, p99 138 → 200 ms. Final run 11.116 → 10.895 Hz, p95 200 → 200 ms and p99 250 → 250 ms. Sampled rail max PSS 87,304 → 82,352 KiB in the final comparison. Final chunk p99 1308 → 1395 ms. No reliable improvement. Keep 442bb6e for performance comparisons. No resolution reduction.
- Universal QA package size 156,848,352 bytes. Disposable Android upgrade attempt rejected, saved preference intact. No owner installation was touched.

### NEEDS PHONE TEST

Physical ARM frame pacing, long-session memory, GPU heat/throttling, mobile touch feel, real presentation latency, on-device material quality and context recovery remain unverified. Emulator software rendering cannot establish either 30 or 60 Hz acceptance.

### NOT DONE

- No seamless world claim. Two orchard samples still incomplete after 1.5 s following a discontinuous move (last 1.647 s). The proxy covers surveyed structural faces, not every prop or banner. Ground tint changes on arrival. Next compare near coverage to a per-cell mask-ready timestamp, separating required detail behind the camera from missing visible content. No speculative cancellation justified.
- Latest guided path has no separate 30-minute soak. Arbitrary coast/obstacle markers may resolve farther away than the nine test sites. All poses and material combinations, compression variants, dynamic reflection coverage and full shadowed volumetrics remain incomplete. LAN stays isolated.
- Signing incompatibility is a delivery blocker. 0.11 certificate 2f959ea37a6bdc7dc15f4bd3bbc031e8570c2188beedda233fc9af570f8228b8 versus this run 861096d54cd488cd679b8abb0d4ae3a3c4dc069736b37bc3c8b496ac99d7e5ee. No original runner key available. No replacement key or package migration authorized. No owner build distributed.

## Internal continuity and sustained play — d816446

### VERIFIED

[Android regression 52678046059](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52678046059) passed. [Capture archive 18213683130](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52678046059/artifacts/18213683130) includes genuine Android views, action videos, landing logs, rail, turn and soak evidence. Software x86_64 emulator only. No owner delivery.

- A 1,804 s normal launcher session stayed in one process through ten 80-actor starts and touchdowns. One optional chart-assisted landing followed by nine unmarked rounds, movement events and no recorded crash or ANR. Maximum of 16 sampled total PSS readings 81,032 KiB, not a peak allocation or GPU budget. A separate seeded marker test landed 1.447 m away. No lobby location choice in normal play. Separate unassisted input test, four ride views including skiff, layout editor, stairs, loft, restart, report export and 60 host matches (25 wins, 35 losses) passed. The long session includes unattended auto-exits and does not simulate 30 minutes of expert input.
- Replay with python3 cover_report.py followed by extracted preview directories from runs 52671784726 and 52678046059. The coarse resident surface now uses actual baked road and soil weights, lighting and slope at the 4 m lattice and the same five tiled materials. Extra resident storage 1,004,004 bytes. Comparing loaded redraw.png against forced missing coverTest.png, mean absolute RGB difference on the central-right ground patch fell from 16.34 to 4.03 levels, p95 from 32 to 9. Whole frame 12.56 to 7.05. Remaining differences include contact shading, banners, fine texture masks and furniture.
- Asynchronous GLES depth probes count fallback terrain with any passing sample before later foliage and HUD. Orchard loading had 61 passing submissions of 92. Of those 61, 16 had centers behind the viewing direction, so a center-only test would be unsafe. Median time from passing sample to full cell publication 790 ms for centers ahead and 584 ms behind, behind the loading UI. No ring overflow. After play began, the orchard walk, turn, second walk and reverse turn crossed one tile with ten full-cell publications. Chart flight crossed six with 29 publications. All seven crossings were resident. Neither route required a terrain proxy in play. This does not test every vegetation overlay or prove an absence of pop-in. The abrupt rail orchard cut still needed 1.493 s for the last incomplete frame.
- Identical repeating meshes at equal dissolve coverage now batch on Low too, with a manual settings override. Excluding the initial straddling counter window, orchard logs counted 6,430 avoided submissions over 403 frames. High surface shading now covers 12 shared dielectric detail maps including rock, timber, ceramics and skiff, plus the fort scan. Seven added derived maps cost 2,446,724 bytes on that path. Derived relief and roughness remain approximations. No new third-party assets.
- Reviewed forced cover, orchard before/after turns, glide and arrival, action 0–3, four effects, combined view, stairs and rides. High water fixture (Hz) 9.833 unfiltered, 9.668 mirror, 5.262 bloom, 5.436 mist, 7.132 grade and 4.559 combined. High dry/wet material fixture 8.001 / 6.671. Keep expensive effects opt-in. No resolution cut.

| Same-run SurfaceFlinger gap bins, ms | 442bb6e | d816446 |
| --- | --- | --- |
| Moving Hz / p50 / p95 / p99 | 11.680 / 74 / 200 / 250 | 11.390 / 74 / 200 / 300 |
| Orchard straight Hz / p50 / p95 / p99 | 14.507 / 54 / 200 / 200 | 14.005 / 66 / 200 / 200 |
| Rail chunk median / p95 / p99 | 372.6 / 1189 / 1262 | 383.2 / 918 / 1188 |
| Largest sampled rail PSS KiB | 86,106 | 85,268 |

Keep 442bb6e as performance fallback. No demonstrated overall speedup. App-stage measurements and geometry visibility are not presentation times. GPU samples unavailable. Diagnostic depth traces ran on the candidate orchard path. Rates vary across runs.

### NEEDS PHONE TEST

ARM frame intervals, real thermal stability, touch response, GPU memory, shader compatibility and visual pop-in across broader play remain unverified. Neither 30 nor 60 FPS has been established. A 30 Hz cap alone cannot guarantee p95 below 33 ms.

### NOT DONE

- No full metallic pipeline, all-pose overlap clearance, all-world visibility guarantee or full physical light scattering. Close opponents can overlap the player's held silhouette. Continuous testing covered one orchard route and one marked glide. Further work should measure transitions of the detailed vegetation layers separately from terrain.
- Signing remains blocked. The 159,351,667 byte QA package certificate 20bf5bfa5d6fcc5683d92bab9fc6492a84dbd60d5269f763d9f05d66b4ed4ecc differs from delivered 0.11.0 certificate 2f959ea37a6bdc7dc15f4bd3bbc031e8570c2188beedda233fc9af570f8228b8. Android rejected the upgrade on a disposable emulator and preserved the saved preference. No access to the original runner key. Do not replace an installation or remove data.

### Separate LAN lab only

- The offline package has no LAN changes. Local JVM RoomTest using the isolated 27363ee source passed code rejection, host plus three guests, capacity rejection, stale snapshot handling, input and seat reconnect on loopback.
- [Android emulator interconnection](https://developer.android.com/studio/run/emulator-networking-interconnect) describes shared virtual Wi-Fi on recent emulators. The earlier harness disabled Wi-Fi, assumed eth0 and waited indefinitely for a missing guest during cleanup. Isolated lab 54175de bounds cleanup, checks wlan0, rejects duplicate addresses and removes port redirection. [52689136733](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52689136733) and [52692772304](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52692772304) with explicit WiFiPacketStream at 2b65ce5 both reached FRAME_OK on two emulators and host peer count one. Both failed the distinct-address prerequisite. No verified guest join. Next use an emulator pair confirmed to have separate addresses on one virtual network and inspect emulator version and netsim association before launch. Do not count tunneling as Wi-Fi validation.
- The prototype is a TCP movement trial with manual address, code, sequenced snapshots and a reconnect ticket. Missing NSD, UDP, interpolation, full match state synchronization, two-phone validation and newer Android permission testing. No deployment.

## Layered locomotion and aim review — 5287ece

### VERIFIED

[891d67d replay](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52694201661) and [5287ece Android regression](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52699464741) passed. Compare [first captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52694201661/artifacts/18219711231) to [revised captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52699464741/artifacts/18220823992). Both are emulator runs. No change of package ID, signing policy, physics scale or world assets.

- Same-clip leg substitutions used to replace the whole lower pose in a frame. The independent 140 ms fade uses the prior rendered joint transforms. Run python3 layer_check.py after mobile.py. Extracted runtime mixer on both real 80-bone meshes held upper rows unchanged across stationary / walking / running / stop. Largest first-frame fractions of the matrix change at 10/15/30/60 Hz were .802/.464/.143/.039. This does not measure joint angular velocity. In a separate mesh audit, every fourth idle key gave 1.759–1.769 m skinned vertical extent for both LODs. No speculative anatomical stretching. LowWalk median shoe drift 55.93 to 0.67 cm/m vs 442bb6e (35/48 contact pairs), mostly the earlier gait fix.
- At 960×540 shoulder-aim.png cropped the bow at 36 degrees. Blending to 44 degrees for that held silhouette retains about 45 pixels above it. The head stays visible across shoulder-base, aim, motion and return. Motion nearly touches the top and intersects the translucent HUD. Camera and item framing are incomplete at extreme angles.
- Final launch, touch aim on/off, movement, stair and indoor routes, mount tests, unmarked jump, optional marker (1.397 m landing error), restart, benchmark export, dual ABI packaging and 60 seeded matches passed. Seven of seven player tile crossings resident, no post-load terrain proxy during measured turn and glide. Cold orchard cut last incomplete 1.024 s. Previous 1,804 s soak applies to d816446 only.
- Separate isolated Java loopback rerun of the LAN lab rejected an incorrect protocol magic before seat allocation and passed four-seat capacity, stale snapshots and reconnect. No network settings changed. Two-emulator duplicate address blocker persists.

### Six graphics controls and cost

On the frozen Low emulator view unbatched.png vs redraw.png gave 158 → 143 submissions at 127,932 triangles, image MAE 0.000903 normalized, 12.581 → 12.389 Hz. Instancing works with no demonstrated throughput win. High 1280×640 comparisons below use the same camera within each pair. Reproduce from extracted captures with python3 route_cost.py DIRECTORY. Differences include HUD time and cannot establish visual quality alone.

| Setting | Image pair | Mean absolute RGB difference /255 | Hz off → on |
|---|---|---:|---:|
| Partial dielectric PBR | dryLand / wetLand | 2.401 | 7.521 → 5.31 |
| Selected planar reflection | skyWater / mirror | 12.817 | 10.119 → 9.407 |
| Bloom | skyWater / glow | 2.308 | 10.119 → 4.996 |
| Depth-aware atmospheric approximation | skyWater / mist | 3.264 | 10.119 → 5.436 |
| Grading | skyWater / grade | 5.128 | 10.119 → 7.631 |

Combined 4.07 Hz. Keep optional effects disabled by default. Two moving comparisons vs 442bb6e showed 13.074 → 12.952 Hz and 10.228 → 10.230 Hz. Second run gap bins p50/p95/p99 86/200/300 → 90/200/250 ms, rail sampled max PSS 76,314 → 82,552 KiB, chunk p99 998 → 957 ms. First run chunk p99 regressed 827 → 1288 ms. Keep fallback.

The last five one-second windows near each swipe separate motion from the stationary warm-up. Median per-frame object-stage wall time varied 1.379–13.184 ms across the two candidates, static scenery 0.745–1.197 ms, upload 0.007–0.016 ms. The object stage includes driver waits and resolve. Render-thread CPU 1.514–13.362 ms overlaps wall time. Neither the upload path nor HUD explains the bulk of presentation latency. Without GPU timings do not attribute the remainder to any single shader. Next instrument avatar palette updates, object submission and swap independently on hardware.

### NEEDS PHONE TEST / NOT DONE

Physical ARM frame pacing, heat, actual GPU pressure, mixed touch input and prolonged latest-version stability remain unknown. Full anatomy and all-pose clearance, true species-specific trees, fully physical materials, dynamic shadowed volumetrics and LAN integration remain open. No new owner delivery. QA certificate b7c80eb6ec3940a7db2ef065a6a77317ecb7c29b3cc3aeb6ad1fb771d2ef5ecc still mismatches 0.11.0. Disposable emulator rejected the update and retained its preference. No owner data touched.

## Regional crowns and action clearance — 0f0271a

### VERIFIED

[Android run 52722689449](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52722689449) passed. [Capture archive 18231984387](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52722689449/artifacts/18231984387) includes grove-10/17/18, shoulder-base/aim/motion/return, action-0 through action-3 videos, marker and ride views, soak snapshots, swap summary and compositor histograms. Compare the orchard and tree views with the [first regional pass](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52706790381/artifacts/18225614640) and [earlier framing](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52699464741/artifacts/18220823992). Review archives expire. No owner delivery.

- grove.py builds eight branchlet textures from the credited Poly Haven island tree leaf images and reuses Grove.bytes from Provenance.md. No new third-party downloads. Three original silhouette interpretations: rounded mango (1,352), spreading banyan with roots (1,404), taller neem (1,343). These are artistic variants, not species scans. Nearby budgets 1,760 / 1,968 / 1,760 triangles. Actual textured mesh projections populate a shared mipmapped 512×1536 distant atlas. Each tree uses three clipped planes at distance. The packer verified all 4,099 centers within 2 mm. A 96-bit mask per cell excludes a backing silhouette only after its matching visible mesh is loaded and fully faded in. Earlier capture showed a doubled trunk, corrected in Dhara-orchard. Viewed the three test locations through normal renderer and HUD. Existing collision footprints unchanged. Near meshes can still look angular.
- Moved the upper status strip beside the menu buttons, lifted the zoomed bow view and eased distinct camera allowances for tall, wide and long items. Capped abrupt turns without changing simulation direction. framing.py projected 1,480 primary and alternate item key poses across two LODs and two settled zoom states at 960×540. Zero out-of-frame keys or top-panel overlaps under these conditions. Reviewed shoulder-motion, aim and action video samples. Bottom inventory, proximity overlaps with the rival, carried props, arrow flight, transition frames, extreme look angles and cramped interiors are outside this geometric proof.
- High roughness now distinguishes seven categories of timber, rock and ceramic detail. Estimated dielectric response only. Low retains the original resolution and optional passes stay off. Frozen instancing test changed 158 → 143 calls with 128,495 submitted triangles in each, 18.464 → 17.440 Hz. Material fixture 10.252 → 8.677 Hz. Water 15.243 Hz, mirror 14.144, bloom 7.687, atmospheric approximation 8.017, grade 9.630, combined 6.358 Hz. These are diagnostic software results. No speedup demonstrated by batching in isolation.
- Earlier e2d9173 crashed inside the emulator's GLClientState::addTextureRec during texture binding in the combined-effects test. 0f0271a synchronizes texture generation, binding and removal across shared contexts. Transfers, sync waits and draws remain outside the registry lock. Combined, fallback and soak then passed. The native stack implicates texture registration, but does not prove the precise cause or permanent resolution.
- Final single-process soak 1,805 seconds, 13 landings (one marked, 12 unmarked), sampled total PSS max 87,253 KiB, no logged ANR or crash. Seeded guided error 1.471 m. All seven ordinary tile crossings resident across turn and glide. Abrupt orchard cut last incomplete 1.142 s. Crouch contact median 0.48 cm/m versus 55.91 control. Host checks include 60 complete 80-actor matches, 54 motion cases, 99 homes, 216 gallery traversals, 198 thresholds, 24 moorings and three bastion gates. ARMv7 and ARM64 packaging passed. Universal QA bytes 159,757,171.

### Matched rendering evidence

Same scripted control 442bb6e on each disposable software emulator. Values separated by arrows compare control to branch within that runner. No pooled hardware inference.

| Revision | Moving Hz | Moving p95/p99 bins ms | Orchard Hz | Rail max sampled PSS KiB |
| --- | --- | --- | --- | --- |
| 1d4761b | 10.783 → 9.857 | 200/250 → 200/400 | 13.558 → 11.372 | 84,342 → 90,359 |
| 0f0271a | 15.943 → 15.268 | 130/200 → 142/150 | 19.367 → 18.195 | 85,921 → 92,365 |

Retain 442bb6e for performance and 5287ece as the preceding integrated fallback. The visual branch remains experimental. The final run improved only some tail bins and regressed average throughput. Chunk p99 854.8 → 960.8 ms.

- Run submit_report.py on extracted previews. Final movement five window medians in ms/frame: object issue 1.698 wall / 1.329 thread CPU, pose computation 0.040, palette upload calls 0.785, optional resolve 0.002. The palette may include an early pass. These stages overlap. Loader fence wait median 6.912 ms on a separate worker, max 73.721 ms.
- [Android trace guidance](https://developer.android.com/topic/performance/tracing/command-line). A separate orchard turn used gfx/view atrace on the disposable emulator. swap_trace.py filters to the GL thread and retains only aggregates. Final 192 eglSwapBuffers samples median/p95 41.341/131.927 ms, nested dequeueBuffer 31.924/71.246 ms, queueBuffer 0.186/6.028 ms. Earlier 126 swaps median/p95 76.663/205.714 ms. Most median swap time coincides with waiting for a buffer. Do not add nested durations or call this pure GPU time. Neither scheduling nor graphics driver blocking can be isolated further from wall-minus-thread time alone.
- [Android geometry guidance](https://developer.android.com/games/optimize/geometry) and [texture guidance](https://developer.android.com/games/optimize/textures) informed the shared atlas, mipmaps and per-instance LOD handoff. No untested compression default enabled.

### NEEDS PHONE TEST / NOT DONE

No physical presentation, low-end thermal, RAM, GPU or device-specific input claims. Next compare hardware frame timelines and buffer pressure against an identical scene with the fallback, and audit held-object clearance during blends and extreme pitch. ETC2/ASTC quality and fallback comparisons, full PBR coverage, photoreal species assets, full volumetric illumination and two-device LAN remain open. LAN unchanged. QA certificate 6dabe1671d0b7c59a3156c42cdcdd73b1285377c9b99ac6a42027ace2da52f0d differs from 0.11. Disposable upgrade rejected with preference intact. No package change, key replacement, owner install or data change.

## Pitch envelope and presentation audit — diagnostic only

### VERIFIED
- Replayed archived Android entry-point turn traces from [first grove](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52706790381) and [0f0271a](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52722689449), both 800×450 game surface. Run `python3 submit_report.py first-directory second-directory` on extracted evidence. EGL swap median/p95 was 76.663/205.714 ms (126 calls) and 41.341/131.927 ms (192 calls). Nested dequeue median 56.806 and 31.924 ms, queue median 0.185 and 0.186 ms. Median turn submission CPU 0.633 and 0.591 ms per frame from window means. These non-simultaneous software runs show queue backpressure, not its hardware cause. Nested waits cannot be summed. No isolated GPU timing, causal speedup or justification for a swap override. Keep 442bb6e as the throughput reference.
- After asset baking, `python3 framing.py --sweep` tested 39,474 samples across nine pitch angles, three zoom fractions, prop keys and adjacent-key midpoints. 4,658 samples crossed an edge and 164 touched the upper panel. `python3 framing.py --pitch-room` tested an experimental pitch-dependent boom extension and pivot lift with the same projections. Zero sampled violations. Default key test still passes. Local travel and courier payloads had identical hashes, so this is repeated coverage, not independent LOD validation. No game camera change. These are unobstructed projections with settled action room, not screen pixels, depth visibility, cross-clip blends or moving obstruction tests.

### NEEDS PHONE TEST / NOT DONE
- No new Android run. Local adb/KVM unavailable and existing smoke.sh uninstalls packages. Next use a fresh isolated AVD for each variant without uninstall or data clearing, skip the upgrade probe, and capture the existing shoulder sequence with full pitch sweeps, stairwell and doorway both directions. Compare baseline and experiment at equal player size near default pitch. Reject visible arm pumping, aim drift, clipping or excessive subject shrinkage before promotion. Preserve 0f0271a and the previous soak. Physical frame timing, hardware compression, remaining material coverage, LAN and the certificate blocker are unchanged.

## Android pitch decision — reject the extended boom

### VERIFIED
- [9270936 run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52736215146), [capture archive](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52736215146/artifacts/18236154185). Compare pitch-{bow,room}-{true,false}-{base,up,mid,down,move}.png. True is legacy. Same app, medium, 960x540 display, scripted touch and live play. Normal views looked similar. More upward room but the extended boom shrank the avatar. In pitch-bow-false-down the lower panel hid much of the player. Stair ascent succeeded but indoor pitch changed subject scale and showed no compelling improvement. The projection test omitted the lower HUD. Restore prior Rig.java. Retain the baseline gesture route and the experiment in history.
- Earlier baseline recording failed with screenrecord SIGSEGV after UPSTAIRS. One retry now requires exit 139, recorder crash evidence, living game and successful ascent. Disposable CI only. Integrated rerun passed 60 matches (25 wins), Android traversal, restart and upgrade rejection with preference intact.
- Software moving control versus experimental branch 12.968 vs 13.082 Hz, p50/95/99 bins 74/200/200 vs 74/200/250 ms. Peak sampled route PSS 85702 vs 91910 KiB. This compares entire builds, not isolated camera performance. Turn swap median 52.527 ms, nested dequeue 41.638 ms. No demonstrated performance gain.

### NEEDS PHONE TEST / NOT DONE
Physical performance, two-device LAN and same-key upgrade remain unverified or blocked. No new soak. Next camera work should constrain minimum torso size and bottom HUD overlap before changing distance, testing obstructed blends and indoor ceilings too. The paired run covers the legacy camera path, not a separate post-revert run.

## Restored camera and ETC2 ground checkpoint 1b18e4a

### VERIFIED
- [Android CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52743340772) and [capture archive](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52743340772/artifacts/18243026347). Restored camera, normal activity, stair ascent, controls, rides, restart, 60 seeded matches (25 wins, 35 losses), 1,805 s emulator soak (11 landings, 11 rounds, max sampled TOTAL PSS 84,097 KiB). Disposable 0.11 upgrade probe retained preferences on rejection. Previous signing limitation remains.
- Following [Android texture format guidance](https://developer.android.com/games/optimize/textures), terrain_blocks.py adds five 1024-square RGBA ETC2/EAC chains including roughness alpha through 1x1. Build-only pinned etcpak encoder. Keep full-size raw fallback. Probe format listing and test upload on context creation. Use whole blocks for incremental uploads. Nominal texture payload 27,962,020 to 6,990,640 bytes, plus 6,990,680 bytes before APK compression for the alternate files. This does not measure actual GPU memory. Independent texture2ddecoder 1.0.6 host decode of all 55 levels yielded RGB PSNR 30.90–36.99 dB per chain, alpha mean absolute error 0.51–0.95 /255. A separate trial of etcpak's own host decoder segfaulted, so that decoder is not used.
- Inspected light.png and rawGround.png, comparable fort ground detail and coloration, and pitch-room-true-move.png and pitch-bow-true-down.png. The stationary Low A/B in one build loaded 5 vs 0 compressed chains. ETC2 vs forced raw software world layer 24.724 vs 24.944 Hz, p50/95/99 histogram bins 40/50/78 vs 40/50/74 ms. No speedup established.
- Moving older 442bb6e control vs integrated 13.082 vs 12.719 Hz, bins 74/146/250 vs 74/138/250 ms. Town estimated peak texture bytes 247158196 vs 225792720, route max sampled PSS 75029 vs 93616 KiB. Max chunk preparation 727 vs 1507 ms. Different assets and streaming paths confound attribution. Turn swap median/p95 51.92/110.18 ms. Retain older throughput reference.

### NEEDS PHONE TEST / NOT DONE
Validate ARM native block sampling and memory pressure, sustained presentation and thermal behavior. No 30/60 FPS claim. Further compression needs a same-build moving A/B including orchard residency and rock color error review before expansion. No ASTC rollout, full material coverage, universal pose clearance, LAN two-device validation or compatible signing key. No package or owner installation change.

## Consolidated phase audit after 1b18e4a

This section supersedes historical "next" lists above. Keep 002dced (delivered), 442bb6e (earlier timing control) and 1b18e4a (post-revert soak). No package, permissions or signing change in this pass.

| Phase | Implemented or tested | Acceptance limits |
|---|---|---|
| 0. Measurement | In-app benchmark and local report, six seeded segments, frame IDs, EGL timestamps when available, separate render callbacks, CPU, geometry and residency counters, optional timer queries, PSS snapshots. | No per-frame OS PSS, physical GPU/thermal trace or guaranteed presentation timestamp availability. SurfaceFlinger histograms are binned. |
| 1. Streaming | Directional warm neighbors, separate worker decode and transfer contexts, sliced local uploads, memory-trim handling, near instances and distant tree cards. Five 1024 RGBA ETC2/EAC mip chains with raw alternative. | Cache misses and preparation latency remain. No universal occlusion, guaranteed 3 ms whole-frame ceiling, zero-allocation proof or ASTC. No change to resolution. |
| 2. Graphics | Instancing and surface controls plus four opt-in High effects. New error handling isolates material/reflection setup and lazy-loads only the selected post programs. Broken mist or bloom programs drop that bit. Incomplete targets fall back to the direct scene. | Material coverage limited to selected scans, stone and facades. Terrain roughness is authored. No complete metallic workflow. Reduced static planar scene excludes characters. Eight samples of height-dependent scattering with depth-aware reconstruction lack shadowed shafts. Color curve rather than LUT. Low and Medium skip the post chain. Default Low, manual selection, no new adaptive resolution. |
| 3. Motion | Skinned avatar, locomotion phase from travel, animated equipment and legs, fixed tick and presentation interpolation, collision-aware shoulder boom, adjustable controls. | The wide pitch experiment remains rejected. No proof of all-pose clearance, fully planted IK on moving slopes or professional motion capture. |
| 4. Play | Manual jump and steering by default, optional pin guidance, 80 actors, two slots, carried/stowed gear, unarmed and alternate actions, separate armor/shield, minimap hit cue, fort, houses and loft stairs, horses, elephant, chariot, river and boats. | Safe touchdown takes over near ground, including redirection from water. An unsafe coordinate is never an exact spawn promise. Trees are authored species interpretations. |
| 5. LAN | Separate [lab commit](https://github.com/avinashverse6/Ranbhoomi/commit/7e1505226889f4794ed56ed5f7e1144971be563d) against the earlier network prototype. Three consecutive JVM runs passed host plus three guests on loopback, wrong version and full-room rejection, stale frames, wrapped heading, recovery and reconnect. Remote positions interpolate over 25–85 ms with no extrapolation. | Separate TCP movement trial only. No NSD, UDP snapshots, synced full match or two-phone validation. The earlier identical emulator Wi-Fi addresses remain a blocker. No network code in the offline package. |

### Landing regression

The old nine-site checks missed deep-water pins. On 512 randomized departures (256 manual, 256 guided) the original solver missed six wet pins by over 28 m, up to 238.23 m. Its final steering tick could also add an approach displacement in the same tick (0.428 m total). Coast.java repeats the seed. Water guidance now labels and marks a collision-checked bank found by a bounded radial search. A final approach never adds a second horizontal movement. The host run redirected 16 pins by up to 129 m. Max error **relative to the updated pin** was 24.22 m and max horizontal step 0.40004 m. The bank search is sampled, not a nearest-point guarantee.

### VERIFIED — integrated a3cc440

[CI 52772502642](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52772502642) / [emulator evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52772502642/artifacts/18254952396). Disposable x86_64 AVD only. Android entry, map taps, unassisted landing, stairs, controls, vehicle probes, minimap feedback, lifecycle, restart, 60 seeded full matches (25 wins, 35 losses, 1,784 bot eliminations), 512 additional departures. Pin miss 1.484 m on land, 1.444 m relative to relocated shore marker. 1,803 s soak reported 13 match loads and 12 touchdowns, peak sampled total PSS 83,540 KiB. Observed all four action events. Action logging now checks a sequence counter across simulation steps because a 250 ms catch-up can exhaust the old 220 ms timer. Regression covers that case; the precise cause of the earlier missed log was not proven.

Reviewed shore-air/land, pitch-room-true-move, combined, individual optics and injected fault images, plus samples from action-3, loft and traverse video. failMaterial preserved base rendering, failMist retained mirror + glow + grade (mask 11), failTarget kept the scene without post. No shader failure was suppressed by the tests. Earlier duplicate deletion caused GL errors and fallback during the mist check; fixed before this passing run. Aerial haze, close HUD overlap at extreme angles and stylized assets still limit realism.

| Software surface, same run | Hz | p50 / p95 / p99 gap bins ms | Max sampled rail PSS KiB |
|---|---:|---|---:|
| Moving old 442bb6e | 10.626 | 82 / 250 / 250 | 86,439 |
| Moving integrated | 10.357 | 86 / 200 / 250 | 81,489 |
| Low stationary ETC2 | 19.334 | 50 / 66 / 98 | — |
| Low stationary raw | 19.441 | 50 / 62 / 110 | — |

Different runner speeds preclude cross-run comparisons. Turn EGL swap median 61.392 ms includes nested dequeue median 49.522 ms. Chunk request-to-ready p50 / p95 / max 315 / 973 / 1263 ms vs control 368 / 1081 / 1195. These are asynchronous delays, not frame durations. No demonstrated throughput gain. Frame-time targets unmet in software.

Internal QA only. CI verified the signed archive. Independent ZIP CRC and checksum passed, 166,610,136 bytes, SHA-256 05181a4483361056636fecb6687ccdbb08ba6fb9873187a309127026040ec001. ELF class/machine checks confirmed ARM32 1/40, AArch64 2/183 and emulator x86_64 2/62.

### NEEDS PHONE TEST

Physical display cadence and thermal stability, GPU timings, ETC2 image quality, working set and touch latency, ARM execution and actual two-device room behavior remain unverified. No new owner testing requested.

### NOT DONE

No release or compatible upgrade. Disposable 0.11 upgrade rejected with INSTALL_FAILED_UPDATE_INCOMPATIBLE, saved preference intact. The historical runner key is unavailable. No key recovery, app replacement or data deletion on any owner device. Approval for a durable signing strategy is separate. Remaining asset, performance and network limitations are in the phase table above.

## Player study and contact checkpoint bf0fc6b

[Reference observations and limits](MOVEMENT_REVIEW.md). Verified on [isolated Android run 52793235985](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52793235985), preview artifact 18260954165. The Android launcher shows no site selector even in profiling. Volume replaces the old fixture row. Smaller status strip, Veteran and Standard selection, deploy/glide, active landing, stair climb, reset, shoulder views, all four mounts and 60 simulations (25 wins, 35 losses) passed. The 512 host descents check expansion, contact recovery and held input. Mixer accepted all four equipped cues, contact, walking, breath and hoof events. Speaker output is unverified. Review showed both deploy and glide stills already open, so record the sequence separately. The bow overlaps the opponent in the close frontal sample. The pilot is small and the horse and character are still the previous models.

Software emulator control a3cc440 vs bf0fc6b moving histogram 14.27 vs 13.42 displays/s, p95 146 vs 200 ms. Orchard 18.12 vs 18.15, p95 134 vs 142 ms. Six-segment trial peak sampled PSS 90065 vs 84228 KiB, integration p99 0.210 vs 0.173 ms, chunk p99 1237 vs 853 ms. This does not establish a throughput gain. Previous run 52787404791 stopped partway upstairs during recording. Its raw1 and packed2 reused old log rows and are invalid. Scope every repeated rail to the live PID, verify the active mode and log a second stair swipe when required.

## Camera and texture decision 8df0bd7

### VERIFIED

[Run 52803262598](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52803262598) passed, [internal preview](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52803262598/artifacts/18266895019). Reviewed drop.mp4 at 2 samples/s. The canopy expands, the distant framing closes over the last 10 vertical metres, and the avatar fills the lower part of the shot at touchdown. The lines leave frame at the top. The transport exit remains a camera cut. The sequence does not establish clearance at all roof edges. All 60 simulated matches and the launcher, flight, steering, indoor stairs, controls, rides, restart and sound stream checks passed.

The following are **software emulator** EGL presentation gaps within six fixed segments, distinct PIDs and mode flags checked. Worst 1% uses reciprocal mean of the slowest intervals. PSS is peak of six samples in KiB.

| Mode | Gaps | Hz | Worst 1% Hz | p50/95/99 ms | >50 ms | PSS |
|---|---:|---:|---:|---|---:|---:|
| a3cc440 |566|16.12|4.21|51.85/133.08/185.97|301|83434|
| Packed A |562|15.89|4.07|51.06/122.77/214.85|300|95223|
| Raw A |565|15.89|4.21|51.10/126.51/208.41|293|92632|
| Raw B |567|16.22|4.61|50.27/138.36/184.81|291|95563|
| Packed B |563|15.93|4.09|50.65/127.80/217.08|288|93520|

ETC2/EAC weight masks saved 8,694,444 bytes peak payload but both packed runs had worse p99 and worst 1% than either raw. No consistent PSS win. Keep the regular mipmapped ETC2 ground photos and raw weights in normal builds. Reserve compressed masks for opt-in profiling. SurfaceFlinger histogram control vs candidate moving 10.04 vs 10.13 Hz and orchard 12.59 vs 12.36, both p95 200 ms. No sustained gain.

### NEEDS PHONE TEST

ARM timing, presentation latency and input response, perceived foot contact, speakers, memory under pressure and thermal stability. Disposable emulator again rejected upgrade, saved preference intact. No owner device changes. The old signing key remains unavailable.

### NOT DONE

This is an internal checkpoint. Keep the earlier timing fallback. No replacement adult or horse asset approved by visual review yet. Further work includes distinct release poses and arrow contrast, cockpit and flight silhouette, new fictional roster, contact drift/turn and surface-blur review, blend coverage, a fresh final soak and eventual isolated multi-device networking. Do not interpret cosmetic progression as adaptive AI. LAN remains separate.

## Default path 9dc357d

VERIFIED in [run 52812131926](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52812131926), [capture archive](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52812131926/artifacts/18269586164). WEIGHT_ETC false, 54 cadence checks, 512 descents, 60 matches (25 wins, 35 losses), 80 participants, normal and slow-view upstairs, four ride fixtures, primary cue streams 3–6, hit 8, step 0, horse 7 and 1, drop video, restart and expected certificate mismatch with preserved preference.

Same-run control vs revised software surface moving 18.37 vs 17.46 Hz, histogram p95 118 vs 138 ms. Orchard 22.39 vs 23.61 Hz, p95 106 vs 110 ms. Peak of six PSS samples 81714 vs 85341 KiB. Integration p99 0.694 vs 0.132 ms, neither had any above 8 ms. This is a functional checkpoint only. Keep the faster control available, with no claim of an overall pacing improvement. NEEDS PHONE TEST and NOT DONE remain as above.

## Traveller checkpoint 4cf2a26

[Android regression](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52820317191) passed, [preview](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52820317191/artifacts/18272302197). Compared portrait, mount, aim and stairs against the 8df0bd7 recording. The newly fitted adult has a different face, hair mass, clothing silhouette and jacket hood. The horse is larger on screen and the old intersecting cloth layers have been removed. In mare-side.png the gate hides part of the animal, so use an additional open pasture view. The new ferry shows a raised lantern and feathered silhouette. The bow at very close range still overlaps the rival in projection. Both 50-key actions now hand off within one key of the final extended pose. Mixer acceptance does not verify sound quality.

Same-run control / revised moving 9.57 / 10.29 displays per second, 250 / 200 ms p95 histogram, peak rail PSS 90850 / 85234 KiB. Software only. Retain all earlier fallbacks.

## Rider fit and action review • d6cd0b2 • internal only

### VERIFIED

[First session](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52832144113/artifacts/18277993900) ran 1,803 seconds across 11 rounds at 52c7257. The new open pasture camera exposed both legs disappearing through the horse. [Repeat session and captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52844649645/artifacts/18284251891) ran 1,804 seconds with 13 rounds and 13 landings at d6cd0b2. Compare pasture.png in each. A horse-only Saddle motion now keeps the near shin visible against the blanket. Minimum lateral shoe distances over keyed poses increased from 36/40 mm to 404/401 mm against a 392 mm bind half-width. This checks sampled vertices, not all deforming intersections. Other seats retain their original clip.

The Android lobby, aircraft, shoulder, orchard, pasture and stair captures show the new adult, compact status panel, original plume transport and preserved landscape. The bow crosses the rival silhouette in the close test. The mount hint covers the boot. The nearest rival repeats the jacket and hair. The horse still has a simplified eye and coat. Standing pivots alternate weight on the player rig. Chakram and Tabar have separate slot, icon, variant, timing and foley coverage. Their four motions share underlying gesture work. Android accepted streams 9 and 10 with audio output disabled. Host tests include 60 matches (30 wins and 30 losses, 1,769 bot eliminations), mixed sizes including 80 participants, drop, stair, mount and inventory checks. Android traversal and restart passed.

### Timing evidence

Each pair uses a3cc440 as control on the same software AVD. Presentation rates in Hz, histogram p95/p99 gaps in ms.

| Candidate | Moving control → trial | Orchard control → trial | Peak sampled rail PSS KiB |
|---|---|---|---|
|52c7257|15.933 (138/200) → 15.548 (134/142)|21.323 (118/138) → 18.249 (130/200)|91200 → 91091|
|d6cd0b2|11.827 (200/300) → 11.785 (200/250)|15.350 (150/200) → 14.882 (200/200)|90443 → 92096|

In the second pair chunk latency p99 fell from 1440 to 1070 ms while integration p99 rose from 0.266 to 1.201 ms with one integration over 8 ms each. Orchard worsened in both comparisons. Keep the faster fallback. No throughput win established or resolution cut.

### NEEDS PHONE TEST

Physical ARM frame pacing, working set, sustained thermal behavior, audio balance and actual touch feel remain unknown.

### NOT DONE

No promotion. Inspect pasture once hints expire, check blended turns and crowded archery, diversify near rivals and isolate orchard submission cost before further rollout. Physical LAN remains separate. The disposable emulator rejected the update because the original certificate differs. The saved preference survived the rejected attempt. No compatible upgrade key is available. Leave existing installations and data untouched.

## 670bb64 • alternate rival and riding review • internal experiment

### VERIFIED

[Android run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52857783408) and [captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52857783408/artifacts/18287198874) compared against [d6cd0b2 views](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52844649645/artifacts/18284251891). The first compile caught a duplicate generated sole helper. Only the instrumentation script now injects it. The repeat passed the launcher, 60 host matches (30 wins, 30 losses, 1769 bot eliminations), Android traversal and restart checks. The 1804-second soak belongs to d6cd0b2.

* pasture.png shows the boot below the blanket edge now that the steering hint sits above the rider. The original horse mesh has an extended face, higher crest, shaded eye, blaze and a looped tail rotation around the animated dock. The capture verifies the silhouette only. The underlying three gaits and simplified coat remain.
* shoulder-motion.png shows Adult 07 on the nearby rival alongside the player's Adult 04. Both assets have Microsoft MIT notices and hashes in Provenance.md. Odd nearby rivals use a separate set of three surfaces sharing the pose and pack. No second skeleton evaluation. Contacts and player shadow sampling exclude the alternate mesh. Two appearances still repeat.
* MOVEMENT_REVIEW.md calls for a clear central corridor. The bow-only camera eases sideways before obstruction checks. The sampled bow moves off the rival's head but overlaps the torso. The two captures are about a second apart, not identical keys. Compare pitch-bow-true-{base,down,up,move}.png. Extreme pitch still clips parts of the held silhouette. loft-game.png retains stair visibility. Settled projection tests passed. No new proof of door-edge or blended-pose clearance.

### Paired software emulator observations

The same runner rebuilt d6cd0b2. The crown shader uses its known cutout material directly, retaining threshold, colour, fog and near-tree rejection. No vegetation density or resolution changes. This is a combined build comparison and cannot isolate a shader gain.

| Measure | d6cd0b2 | 670bb64 |
|---|---:|---:|
| Moving presentations/s |10.243|10.631|
| Moving p50/95/99 histogram ms |86/200/350|78/200/300|
| Orchard presentations/s |12.621|12.981|
| Orchard p50/95/99 histogram ms |62/200/250|78/200/250|
| Peak of six rail PSS samples KiB |93959|111332|
| Chunk count and median/p99 ms |44, 308.8/1168.0|54, 462.6/1598.0|
| Integration p99/max ms |0.275/43.622|2.501/15.911|

Across 41 and 40 SUBMIT intervals in control-rail.txt and Dhara-rail.txt the median issueWall fell from 1241 to 857.5 while issueCpu rose from 496 to 541.5 and palette from 249 to 473 in raw log units. Pose median stayed 56. These are interval counters, not GPU timings. Different request counts and initial PSS make cold residency an important confounder. Retain d6cd0b2 as preferred over this experiment. Next isolate alternate texture residency with identical requests and continuous camera movement before considering promotion. No evidence here for a driver rewrite.

### NEEDS PHONE TEST

ARM graphics memory, frame pacing, sustained thermal load, audio quality and feel remain unverified.

### NOT DONE

No promotion or delivery. No post-change long soak, complete horse gait replacement, full camera clearance, photorealism or two-phone LAN validation. The disposable emulator rejected the signature mismatch again and retained its saved preference. The old key remains unavailable. Do not modify existing installations.

## Rival texture isolation • 226417c • internal only

### VERIFIED

[Android run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52869662227) and [AVD screenshots, recordings and text logs](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52869662227/artifacts/18294537534). The prior run 52865463358 completed its four trials but lost the emulator during forceHud (Zygote restarted). The rerun starts fresh disposable AVDs between independent fixture groups, never inside the trial sequence or soak. It passed 60 simulations (30 wins and 30 losses), Android entry and restart, movement, stairs, mounts and a continuous 1806 seconds with 13 rounds and 12 landings.

Only Adult 07's three 1024-square chains changed. Same source pixels and mip levels, ETC2 RGBA8/EAC after a driver format and upload probe, original RGBA8 if unavailable. Raw sidecars remain in the package. The rival-only profile override exercises the uncompressed path. The packed payload is 4,194,384 versus 16,777,212 bytes. Whole-route peak texture accounting dropped from 243,268,984 to 230,686,156 bytes. These are API payload estimates, not measured driver allocation. No tier, geometry, resolution or foliage reduction.

Use rival_report.py with Dhara-rail.txt, rawA-rail.txt, rawB-rail.txt, blocksB-rail.txt in order. Each cold launch uses the same binary and benchmark button. All four completed the same 60 first-request groups by region, cell and priority. Presentation gaps exclude region changes. PSS is sampled six times per run.

| Path | Peak sampled KiB | Median ready ms | Presented Hz | Gap p50 / p95 / p99 ms |
|---|---:|---:|---:|---|
| ETC2 first |94303|402.98|15.69|51.51 / 145.91 / 203.74|
| RGBA first |122909|407.45|15.87|51.85 / 139.38 / 196.19|
| RGBA second |116182|449.82|15.62|52.38 / 144.43 / 198.37|
| ETC2 second |100182|381.13|15.56|51.83 / 146.22 / 201.22|

Earlier completed quartet in 52865463358 yielded 338/426/337/418 ms median readiness respectively. No repeatable causal loading win. Across the slowest ten numeric CELL_SPLIT completions per final rail log including startup, mean request-to-dispatch was 906/1179/923/1013 ms and texture work 9/8/18/9 ms. Next correlate the preceding worker task and its occupancy with each delayed request. Do not assume speculation or decode caused that wait.

Separate 670bb64 control versus 226417c moving 9.695 → 9.876 Hz, p95 250 → 200 ms. Orchard 12.432 → 12.218 Hz, p95 122 → 200 ms. The earlier pair had moving 10.153 → 10.306 Hz but p95 200 → 250 ms. Keep this as a memory checkpoint only. Retain d6cd0b2 performance fallback and 670bb64 visual control. Compared shoulder-motion.png to the prior run, inspected pasture.png, loft-game.png and both orchard views. Rival jacket and hair remain visible, rider boot clears the hint, bow still overlaps the torso. No claim of pixel identity or universal clearance.

### NEEDS PHONE TEST

Actual ARM resident memory, driver support, sustained frame pacing, touch feel, sound balance and thermal behavior remain unknown.

### NOT DONE

No throughput acceptance or promotion. Full gait replacement, extreme camera clearance and physical LAN testing remain open. The isolated upgrade attempt again rejected mismatched signatures and preserved the test preference. No signing or owner data changes. No release.

## Worker occupancy and gait • d0ff47c

### VERIFIED on disposable software Android

The earlier 906–1179 ms figure combined startup, decoder FIFO delay and permit wait. It was not a CPU decode measurement. [First experiment](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52881495131) traced 196 jobs per run and no generation invalidation. Startup's nine numeric requests spent 650–705 ms on average behind direct tasks, including ground, sky, first district, courier and Continuity. During motion the slowest bursts were demand jobs at FIFO positions seven and eight. No preceding warm job overlapped the ten longest request-to-read intervals. Profile-only QTRACE records generation validity, queue lane and depth, identity, completed queue size, ticket availability, priority and producer intervals. Lane times overlap. Use worker_report.py and occupancy.py with Dhara, extraA, extraB, normalB rail logs in that order.

Unrestricted third ticket, 59 matching groups, p95 request to integration 814 / 641 / 785 / 1048 ms. Worst extra-ticket presentation p95 114.68 ms versus 109.05 and 106.30 on two. Do not adopt globally.

[Pressure-gated follow-up](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52887930350) admitted the third ticket only for four or more missing demand cells and an empty completed queue. Same assets and resolution across all four launches, 60 matching groups. Values below are from this second run only.

| Tickets | Median/p95 dispatch ms | Median/p95 ready ms | Median/p95 integrated ms | Present Hz / p95 ms | Sampled peak PSS KiB |
|---|---|---|---|---|---|
| 2 |44/590|267/877|324/924|22.42 / 107.61|96441|
| burst |34/554|201/674|222/730|22.63 / 108.36|94180|
| burst |62/593|326/781|342/784|22.59 / 110.21|95711|
| 2 |21/599|261/841|284/857|22.29 / 110.08|92470|

The two normal runs spent 442 and 400 ms of their slowest ten cells' average 623 and 608 ms waiting for permits across preceding and current decoder tasks. Concurrent producer staging occupied 499 and 458 ms. Direct non-cell work included pickup and ride meshes. The result supports transfer backpressure rather than speculative starvation. Burst mode improved both adoption tails but median adoption was inconsistent and presentation did not clearly improve. Leave it emulator opt-in only. Keep rival ETC2 with original fallback for the verified 12 MiB payload saving only. The integrated two-ticket build passed 1800 seconds, 13 rounds and 12 landings. Standing ankle offsets now ease into walking, checked at six cadences and both directions. This does not establish full-body foot locking.

## Fighter and lighting acceptance decisions

- [Android vertex guidance](https://developer.android.com/games/optimize/vertex-data-management) informed a shared 450-vertex, 672-triangle pair of original shoulder guards. Four existing upper arm segments animate the stepped bands. One existing white texture, one opaque part when equipped, no new skeleton or collision. Both licensed adult bodies stay in use.
- [Filament material model](https://google.github.io/filament/main/filament.html) informed the squared roughness and tinted specular approximation on the guards and chakram. A directional rim now favors the key-light side. This is inexpensive vertex shading with constant class parameters. Skin and cloth retain matte diffuse shading. No claim of complete mapped PBR, per-pixel metal masks or calibrated skin scattering.
- Reuse High opt-in water reflection, quarter-scale eight-sample depth-limited mist with depth-aware upsampling, bloom and grade. No general mirrors, extra global shadow pass or shadowed volumetric shafts. The mist bands are synthetic. Keep expensive effects disabled by default.
- [Motion accessibility principle](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) informs the saved Impact roll option, off by default. A successful game impact can rotate the view up vector for 200 ms with a decaying envelope. No camera position or aim ray change. Keep local actor flash, recoil and minimap cue. No global pause or full-screen marker.

### VERIFIED • visual experiment 6aa2552

[Android CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52897758526) passed 60 simulations, actual launcher, controls, landing, mounts, stairs, restart and graphics fallback checks. [Evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52897758526/artifacts/18303419558) includes ping-3.png, ping-9.png, shoulder-motion.png, action-3.mp4, mirror.png and mist.png. Review against [unarmored reference](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52881495131/artifacts/18297642012). The action fixture grants both actors a vest and enables the roll for inspection. Live matches still require the pickup and default roll off. The separate shoulder-motion.png capture has no vest and does not demonstrate the opt-in pulse.

Compared with MOVEMENT_REVIEW.md, the rear head stays left of the reticle and both newly layered guards remain distinct around the hood. Six samples of action-3.mp4 at 5 Hz from 0.7 s show the rise and amber release but still overlap the close rival. Broad, regular bands still look stylized. Fixed game-space contact flash and minimap cues remain. Unit tests cover camera pulse bounds and decay. Subjective comfort and all blended pose clearances remain open. The bridge scene shows a localized reflection and subtle mist. No claims of physical accuracy or image parity with commercial games.

### Rejected for performance promotion

Same AVD run, d0ff47c → 6aa2552. Moving 15.244 → 13.571 presentations/s, histogram p95/p99 138/200 → 200/300 ms. Orchard 18.598 → 17.290, p95/p99 134/200 → 146/200 ms. Six-region pooled raw presentation timestamps 23.20 → 21.11 Hz with p95 106.18 → 117.48 ms. Peak rail PSS 85480 → 99299 KiB, identical texture accounting 230686156 bytes. In 58 common request groups median readiness was 228 → 429 ms. This is an observed regression, not attribution to one shader. Normal routes do not force armor. Keep d0ff47c with two permits as the preferred integrated checkpoint, 226417c and earlier fallbacks intact. Next isolate metal shading in a separate program for equipped opaque parts only, avoiding new uniforms and arithmetic on all skinned models. Compare bare and armored close views on both sides with equal lighting before considering adoption. No repeat long soak for the rejected experimental image.

### NEEDS PHONE TEST / NOT DONE

No physical ARM frame timing, thermal, audio, motion comfort or two-phone LAN evidence. LAN remains separate. No full-body motion replacement, comprehensive material maps, or universally clear close-up archery. The emulator rejected the mismatched signing certificate and preserved the saved preference. No compatible original key or owner-device changes. No intermediate release.

## Courier, four-foot motion and Android recording isolation

### VERIFIED on host and disposable Android 30 x86_64 SwANGLE

[fd22cac](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52939795625) passed with [recordings](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52939795625/artifacts/18325938583). The unchanged game in [28952d2](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52961865990) passed again with [three extra mounted recordings](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52961865990/artifacts/18331598864). Only the test script changed between these commits. Preserve d0ff47c as performance fallback.

- Maintained the licensed Rocketbox skin topology and existing notices. Changes include swept scalp and opacity shell, restrained cloth dye, muted metal edges, new animal drapery and shared horse shaping on the chariot. No private reference imagery embedded. No replacement face scan or new anatomical rig.
- Ride gait advances by interpolated ground distance. The independent mounted animation slot blends stationary, walking and faster poses. The offline contact solve bakes 33 keys per moving clip. cast/hoof.py checks loop equality and skins actual foot vertices over 20 support intervals across five clips. Largest longitudinal centroid excursion on a flat support was 1.43 mm, max vertical error 10 mm. These bounds exclude transitions, turns and slopes. The wheel loop closes but rotation is not speed-matched across all gaits.
- 60 seeded matches (24 with 79 rivals), 30 wins and 30 losses, 1,769 bot eliminations. Android launch, steering and landing, stairs, inventory, action audio streams, mounts, restart and graphics toggles passed. The fd22cac soak ran 1,804 seconds with 14 loads and 14 landings. Package check passed for ARMv7, ARM64 and x86_64 native libraries, packed assets and zero requested permissions. Candidate size 175,094,417 bytes.
- Fresh stair recordings maintained the same audioserver PID across the stair swipe and mandatory UPSTAIRS check for both versions. The later missing impact in 51227c7 and c457ab4 came from freezing simulation at two seconds before tapping. Removed the freeze, retained impact and required primary action and stream 6. Run 88c3380 lost ADB at the mist fixture. Isolating the atmospheric tests on another boot restored the full suite at unchanged resolution. Emulator has audio output disabled, so stream creation does not verify audible playback.

| Same-run presentation comparison, d0ff47c to candidate | District Hz | District p95/p99 ms | Orchard Hz |
|---|---:|---:|---:|
| fd22cac | 13.123 → 12.742 | 200/250 → 200/200 | 15.817 → 16.408 |
| 28952d2 | 9.717 → 9.954 | 250/300 → 200/250 | 12.148 → 12.358 |

SurfaceFlinger histogram bins. No consistent throughput win. In fd22cac peak of six sampled rail PSS readings fell from 93,895 to 85,933 KiB. Resource integration p99 rose from 0.141 to 0.260 ms, chunk median fell from 273.712 to 245.130 ms but maximum rose from 1253.804 to 1418.394 ms. Keep the older fallback. No improvement claimed in terrain backpressure.

In reversed A/B High action runs (960×540) bare, vest, metal and roll averaged 16.46, 16.01, 16.57 and 15.62 presentations/s respectively. Repetition in 28952d2 gave 12.69, 12.37, 12.66 and 12.00. These are whole-window rates. The High plate shader is separate from normal skin. Roll remains opt-in and off by default.

### NEEDS PHONE TEST / NOT DONE

No physical ARM timing, thermal, acoustic or two-phone LAN results. The recovered signed 0.11 package rejected the emulator update with INSTALL_FAILED_UPDATE_INCOMPATIBLE and preserved the saved preference. Its original key is unavailable. No signing or owner installation changes. No APK delivery. Mounted camera is still vulnerable to low shelter roofs and overhanging foliage. Close bow view overlaps the rival. Clothing, hair and animal details remain simplified relative to the art target. Full normal/roughness coverage and complete district-specific art remain open. LAN remains isolated.

## Contextual controls • c0868b3

### VERIFIED

[CI 52970150209](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52970150209) passed. [Emulator evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52970150209/artifacts/18333974246) includes ground-offer.png, inventory.png, shoulder-motion.png, pasture.png, drop.mp4 and gait-0 through gait-2. Original Canvas paths distinguish jump, canopy, pickup, armor, supplies and boarding. Existing control centers, mirrored placement and tap rectangles are unchanged. Both loot surfaces share one item renderer. Quiver counts cap at the actual remaining capacity. Observed matching Rare ×1 Reed bow and Take icons on ground and pack, Upgrade in the action view and Dismount in pasture. Touch evidence includes EQUIPPED 3, JUMP_V 5.0 and PACK_PICKUP 3. Mandatory stairs with stable audio process, restart, 60 simulations including 24 full-size rounds, ABI and asset checks passed. APK 175,098,513 bytes. No release.

Same run d0ff47c → c0868b3 district 14.659 → 14.710 presentations/s, p50/95/99 bins 62/150/250 → 62/200/200 ms. Orchard 18.030 → 18.442, p95/99 unchanged at 130/200. Peak rail PSS sample 95,378 → 92,576 KiB. Integration p99 0.963 → 0.701 ms and maximum 45.112 → 12.848 ms, one over 8 ms each. Chunk median 206.411 → 239.339 ms, maximum 955.631 → 701.313 ms. Mixed results, including worse district p95. No performance promotion.

### NEEDS PHONE TEST / NOT DONE

The 30-minute soak predates this HUD-only change. Default landscape touch checked on the emulator. Exhaustive customized control widths, mirrored icon readability, screen-reader operation, long-run handset pacing, physical sound and two-client LAN remain unverified. Preserve prior fallbacks. Next inspect camera lines around overhead foliage, the fort gate banner and low roofs in the mounted recordings. Keep gameplay collision independent from camera visibility. No data or signing changes.

## Mounted visibility, wardrobe and render cadence

### VERIFIED • checkpoints before final canopy review

- [5d42e2b](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52979267915) passed. [Capture set](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52979267915/artifacts/18342010161). The original licensed character now carries bind-space leather banding over a muted jacket, dark trousers and brown footwear. The garment material follows the existing UVs, without an extra texture sampler. The Mare and Rath share a raised neck profile and 360 additional opaque triangles bound to the neck. Human contact and framing, mounted stance, both ARM package checks and the Android gameplay suite passed. The soak ran 1804 seconds with 13 landings across 14 starts.
- [92b44fe](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52993031294) passed. [Capture set](https://github.com/avinashverse6/Ranbhoomi/actions/runs/52993031294/artifacts/18345842707). The close-actor lateral camera offset now persists through zoom for actors in line of sight, with a converging view toward the close scene. No aim input, game action, physics or hitbox changes. At 330 px comparison width the player and rival head centers in shoulder-aim.png separate by approximately 56 px versus 35 px at c0868b3. The full pose can still overlap during release. The independent new gait-roof.mp4 fixture exposed the boom lifting through eaves at 7.4 seconds, despite the first two-sided mesh checks passing. This checkpoint remains a fallback, not a solution to all camera obstruction.
- The late callback scheduler now rephases missed 30 Hz slots rather than issuing an immediate catch-up request. It does not change fixed-step simulation or lower resolution. A synthetic 90 Hz trace with a late callback previously produced 22.2 ms intervals, a 120 Hz trace produced 25 ms. CadenceTest asserts no interval below 33 ms in interrupted 30 Hz request sequences plus steady count checks. Render requests and actual presented frames are different metrics. See [Android frame pacing](https://developer.android.com/games/sdk/frame-pacing) and [Choreographer timestamps](https://developer.android.com/reference/android/view/Choreographer.FrameCallback).
- Matched d0ff47c → 92b44fe, SwANGLE. District 14.314 → 14.819 Hz and histogram p95/p99 146/200 → 142/200 ms. Orchard 17.626 → 17.560 Hz and 138/200 → 138/150 ms. Rail PSS maximum across six samples 94,242 → 109,386 KiB. The six-route pooled presented gaps, excluding phase boundaries, gave 21.65 → 21.90 Hz, p50/p95/p99 39.01/107.24/152.49 → 37.94/111.44/139.92 ms. Slowest 1% mean-gap reciprocal 5.53 → 5.93 Hz. Frame gaps above 50 ms 39.45% → 36.01%. Two resource integrations exceeded 8 ms, worst 16.971 ms. Timings do not establish a general win.

### VERIFIED • 6e9a08d integrated internal checkpoint

[Android run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53005838690) and [actual captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53005838690/artifacts/18351082920). Compared to 92b44fe, gait-roof.mp4 at 7.4 seconds no longer shows a full dark panel. The rider and route remain visible under the eave. The same elapsed sample of gait-1.mp4 now shows the rider instead of a large branch. These are repeated input traces, not identical simulation timestamps. The game bakes large elevated faces into a camera-only index with 41,126 entries including duplicate cell margins, about 1.48 MB raw. Opposed segment checks passed at each indexed centroid. The lens now checks clearance on its final upward movement. The depth fade includes intervening branches on mounted cameras. No change to hit volumes, game movement speed, input layout or render resolution.

60 simulated matches including 24 at 80 participants, 30 wins, 30 losses and 1,769 bot eliminations. Local gallery test 216 traversals and Motion 54 runs. Android entry, free landing, stair ascent with stable audio process, pickup, jump, inventory, mounted actions, graphics toggles, restart and 1,805 s emulator soak (11 starts, 10 landings) passed. The soak is continuous, not eleven guaranteed complete games. Signed package 175,446,734 bytes with ARMv7/ARM64/x86_64 native entries. Only x86_64 executed. SHA256 7cf569e8ed8028c82908ae749f6b7d0bc109c9c3a98645cd445332bfca843e22.

| Same-run SwANGLE metrics | d0ff47c | 6e9a08d |
|---|---:|---:|
| District presentations/s, histogram p95/p99 ms | 10.221, 200/350 | 10.059, 200/250 |
| Orchard presentations/s, histogram p95/p99 ms | 12.347, 200/250 | 11.959, 200/250 |
| Six routes pooled positive presentation intervals | 538 | 549 |
| Mean Hz / slowest 1% Hz | 15.13 / 3.88 | 15.57 / 4.16 |
| p50 / p95 / p99 ms | 53.43 / 138.78 / 220.44 | 54.47 / 123.54 / 193.94 |
| Gaps over 50 ms | 60.59% | 59.93% |
| Render thread CPU / wall p95 ms | 8.01 / 17.43 | 7.72 / 14.37 |
| Resource integration p99 / maximum ms | 0.164 / 0.217 | 0.251 / 7.483 |
| Chunk median / p95 / maximum ms | 441 / 1326 / 1479 | 330 / 1179 / 1308 |
| Highest sampled rail PSS KiB | 101450 | 109363 |

Pooled gaps use sorted distinct positive display stamps within each phase, no phase crossings. Slowest 1% uses reciprocal of mean of longest ceil(N/100) gaps. Mixed trials, including slightly lower district and orchard throughput. Keep the d0ff47c fallback. The evidence supports the camera and wardrobe changes, not a claim of faster handset rendering.

### NEEDS PHONE TEST / NOT DONE

Actual ARM frame pacing, thermals, memory under pressure, audio output and two-device LAN remain unverified. The isolated emulator rejected the different 0.11 signing certificate and retained its saved preference. The old key is unavailable. No replacement, owner install or data changes. Do not distribute a partial APK.

The gate banner can still hide the horse muzzle at contact. The near-actor camera opens a gap but cannot guarantee separation for every bow pose, shoulder side and obstacle. The new straps and materials retain the existing human topology. Horse anatomy, rider seat deformation, full regional material coverage, complete cinematic motion and lighting remain short of the reference. No comparison to handset 30/60 FPS can be made from SwANGLE. Preserve LAN isolation. Next prioritize measured driver wait and pressure on authorized ARM hardware if available, and review gate fabric clearance separately from gameplay collision.

## Gate clearance and rigid object visibility

### VERIFIED • ccbf8e7

[Android CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53019546093) with [emulator recordings](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53019546093/artifacts/18357148513) compared to the pinned immediate predecessor 6e9a08d, preserving d0ff47c as an earlier performance fallback. 1,805 s soak with 12 starts and 12 landings. Native resolution choices unchanged. Original gate textiles on both sides now terminate more than 3.7 m above the plinth. The cloth no longer masks the rider. mare-side.png revealed the mare's nose still crossed the stone pier, motivating the following geometry test.

The courier's crest, temples and jawline were reshaped in bind coordinates. The horse neck and chest contour and tail fan were refined with matching tack and mane adjustments. The armature and animation counts are unchanged. The camera uses slightly more lateral spacing around visible close actors. Compare shoulder-aim.png and portrait.png. The rival's torso now clears the bow in the reference aim pose. A transient release overlap is still possible.

For rigid, upright, yaw-only draws use a vertical range and enclosing horizontal radius from actual part bounds. Exclude rigged, carried, rolled, missile and special-effect transforms. No change to scene density, quality tier, distance budget or hit volumes in this experiment. Town mean calls 81 → 75, triangles 69,817 → 56,396. Orchard mean calls 61 → 55, triangles 64,030 → 56,414. District presentations/s 10.274 → 10.973, histogram p95/p99 200/300 → 200/250 ms. Orchard 12.284 → 12.759 but p95 worsened from 126 to 200 ms, p99 remained 250. Peak rail PSS sample 96,601 → 93,956 KiB. Chunk p95 1,113 → 1,296 ms. This supports reducing unnecessary submissions. It does not establish reliable pacing.

### cb0ff12 — internal gate and pacing regression

**VERIFIED** · [Android run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53033244407) · [Recordings and traces](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53033244407/artifacts/18361463682). After a disposable emulator disconnected during package cleanup in 53032094210, the rerun used a fresh test boot before cleanup and disabled incremental install. All mandatory tests retained. Universal package 175,483,598 bytes, SHA256 f1603390f0e710fc813ba618338981588486ca7c8803cf01dd76aa272ec4c50b, verified native timing libraries for ARMv7, ARM64 and x86_64. 60 seeded outcomes (30 wins, 30 losses), 1,801 seconds with 14 rounds and 14 landings.

Mare only, added a narrow forward clearance test against blocked approaches based on the animated mesh envelope. Estimated straight pier clearance improved from −0.383 to +0.085 m. 20 gate checks across 5/10/20/60 Hz, including the obstructed stall approach. Compared mare-side, pasture, portrait and shoulder-aim captures with 6e9a08d. No fabric across the mounted view or obvious nose penetration at the sampled pier. Close aim clears the rival in that test. Silhouette changes are modest.

Paired software emulator results against 6e9a08d, unchanged settings. District calls 82 → 74 and triangles 70,250 → 55,931. Orchard 60 → 56 and 64,082 → 56,615. District surface presentations/s 9.918 → 10.333 with p95/p99 bins 250/300 → 200/300 ms. Orchard 12.653 → 13.170 with unchanged 200/250 ms. Across within-phase rail timestamps, 546 → 569 intervals, p50/95/99 ms 52.55/134.64/225.02 → 51.93/134.36/175.72, slowest 1% reciprocal mean 3.76 → 4.59 Hz. Over 50 ms 54.76% → 54.31%. Highest sampled PSS 107,733 → 105,865 KiB. Chunk p95 1,406 → 1,031 ms but integration p99 0.187 → 0.214 ms. Retain the reduced geometry work. Timing varies across runs and still misses the pacing goal.

Rechecked paired graphics captures. Median submissions for batching 136 → 130, material response 136 → 136. From skyWater at 58 calls, simplified planar reflection 66, bloom 62, depth haze 60 and grade 59 individually. Haze approximates scattering. Material maps cover selected surfaces. Keep expensive passes optional.

**NEEDS PHONE TEST** · ARM frame pacing, sustained memory and heat, audible playback and two-device LAN remain unverified.

**NOT DONE** · Consistent frame delivery and sub-second chunk readiness, exhaustive blended release and camera clearance, full material coverage and physical LAN acceptance. Preserve the earlier timing fallback. Disposable emulator rejected the update with INSTALL_FAILED_UPDATE_INCOMPATIBLE and retained the saved setting. Original 0.11 signing key unavailable. No compatible upgrade or release.

### Integrated acceptance review after cb0ff12

**VERIFIED — offline bake only.** Rebuilt mobile.py before and after changing how roughness is filtered at distance. All 13 relief chains preserve every base pixel and every normal and occlusion byte. Both mobile outputs total 391,753,436 bytes before packaging. The fort's 87,381 lower-level roughness samples changed by +2.93/255 on average (range −1 to +37). The other 12 maps each changed by less than one code value on average. The filter averages fourth-power roughness and adds bounded normal variance scaled for the shader. This estimates unresolved surface detail. It requires no new runtime samples, texture storage or resolution reduction. Run python3 test_finish_mips.py for flat, varying, saturation and channel invariants. Both tests passed. Keep cb0ff12 as the tested Android reference until paired captures establish the result.

| Phase | VERIFIED on previous Android reference or host | NEEDS PHONE TEST / NOT DONE |
|---|---|---|
| 0 | Seeded rail and presentation traces, PSS snapshots, benchmark report path | Physical presentation timing, GPU timings where supported and sustained thermal results |
| 1 | Paired geometry reduction, terrain compression fallback and repeated 30-minute software soaks | District and orchard p95 still 200 ms in the last emulator pair. No stable 30/60 claim. Validate readiness during ordinary turns. |
| 2 | Six toggle comparisons above, architecture and terrain relief, selected water reflection, conditional bloom, depth haze, grading and instancing | New mip filter needs same-view comparison. No complete scanned material coverage, full volumetric integration or all-scene reflection. |
| 3 | Fixed-step and stair tests, close aim reference, mounted gate clearance | Reviewed action-3.mp4 at four samples/s. Brief projected item and rival overlap around release remains. No exhaustive blended pose, indoor or physical touch clearance claim. |
| 4 | Manual drop and guided path, 80 participants, seeded outcomes, mounts, movement and graphical controls | Human and mount likeness remains approximate. Audio output and responsiveness require hardware. |
| 5 | Separate LAN laboratory retained | Integrated rooms, reconnect and two physical clients remain outside offline acceptance. |
| Distribution | cb0ff12 packaging checks and disposable upgrade rejection above | Missing original private signing key blocks a compatible update. Preserve installed data. No delivery approved here. |

Next compare a slow approach to the fort and a shallow-angle pan along the same facade with materials enabled versus cb0ff12. Check distant highlights, seams, base detail, thermal pacing and presentation gaps independently. Do not count this filter as a frame-rate improvement.

### ddc21ee — integrated Android evidence and acceptance decision

[Successful run 53045598864](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53045598864) · [Emulator captures and traces](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53045598864/artifacts/18365418892). Keep cb0ff12 as the preferred offline checkpoint. Retain ddc21ee for material testing only. No release.

**VERIFIED** · 60 seeded outcomes (30 wins, 30 losses), 20 mounted gate checks, Android entry and scripted interactions. Universal DEX, GLES3 and native libraries for ARMv7, ARM64 and x86_64. Internal APK 175,483,598 bytes, SHA256 64434bd932172f05344c88a42e98e8d53d4c2d273f3c5bfa819e30397c31abfb. The 1,801 s soak belongs to cb0ff12. No new soak result in this run.

| Software emulator, same seeded routes | Same-run 6e9a08d | ddc21ee |
|---|---:|---:|
| District presentations/s and p50/95/99 gap bins ms | 12.995 / 70 / 146 / 200 | 14.615 / 62 / 146 / 200 |
| Orchard presentations/s and p50/95/99 gap bins ms | 15.847 / 62 / 146 / 200 | 16.339 / 44 / 150 / 200 |
| District mean draws and triangles | 82 / 70,380 | 74 / 56,066 |
| Orchard mean draws and triangles | 60 / 64,006 | 56 / 56,793 |
| Rail intervals and rate Hz | 700 / 19.99 | 729 / 20.69 |
| Rail p50/95/99 ms | 40.72 / 113.53 / 166.77 | 40.15 / 106.24 / 148.30 |
| Rail 1% low Hz and gaps over 50 ms | 5.37 / 37.86% | 5.99 / 37.17% |
| Peak sampled rail PSS KiB | 98,171 | 95,682 |
| Chunk count and p95 ms | 52 / 852.261 | 48 / 976.312 |
| Integration p99 ms | 0.205 | 0.199 |

Within each rail phase, difference unique positive presentation timestamps. The 1% low is the reciprocal of the mean of the longest 1% of intervals rounded up. Previous cb0ff12 rail ran at 16.16 Hz with p95 134.36 ms, but even the unchanged district control rose from 9.918 to 12.995 presentations/s between jobs. The paired control predates the geometry culling change. No isolated pacing gain attributable to the mip filter.

Reviewed wetLand, mare-side, Dhara-orchard and shoulder-aim against [cb0ff12 evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53033244407/artifacts/18361463682). The 1280 × 640 wetLand wall crop x [215,492), y [75,170) differed by only 0.00010 mean absolute RGB code units on a 0–255 scale. No convincing visible improvement there. Rider framing differs, so do not use that pair as a pixel benchmark. Aim remains separated in the static pose. Sampling action-3.mp4 at 4 Hz shows the bright release trace crossing the rival silhouette. This alone does not establish mesh penetration. Before changing animation, isolate prop, trace and target projections at release with the same camera.

**NEEDS PHONE TEST** · ARM presentation and thermal stability, memory, sound and touch response. Two-device LAN remains unverified.

**NOT DONE** · The phase table above still applies. No reliable frame-time target, comprehensive material or blended-pose clearance, or integrated LAN acceptance. The disposable update test rejected the mismatched certificate and retained its preference. Original signing key unavailable. No compatible in-place upgrade.

### 43d9463 — integrated offline recovery checkpoint

**VERIFIED** · [Integrated Android CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53071110866) and [actual recordings, captures and timing logs](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53071110866/artifacts/18376955431). Preserve cb0ff12 as fallback. [840e2c0 release comparison](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53057540702/artifacts/18373146462) restored the exact cb0ff12 mobile.py bake. The distance-filter experiment is inactive. Two earlier emulator disconnects interrupted separate jobs. Fresh disposable boots between test groups retained assertions. No release.

* Before, action-3.mp4 at about 2.12–2.30 s showed a thick detached amber streak crossing the backpack. The overlay used the in-flight transform even during the hand blend. Suppress the separate local bow trail for close events and during the hand blend. The sampled release in both new recordings retains the thin projectile and impact pulse. This does not change hit tests or simulation. Reviewed shoulder-aim and mare-side as well. A projectile crossing the recipient at contact is expected.
* Bounds-check mask decode, request ARGB_8888, validate row layout and cap raw dimensions before allocation. Fall back to neutral data appropriate to the texture type. Injected corrupt mask plus actual rejected land and river shader variants logged all three recovery markers. recover.png and reference.png both show the player, terrain, architecture, vegetation and HUD. Fallback terrain has less material detail. The simpler shaders retain the vertex layout. Persistent mesh read errors get one retry for supported exception types and a visible retry/close path if exhausted.
* Retire unused shared part textures only after loading, pending and queued work has drained. Keep an 8 MiB soft idle pool and retire at most two dormant part textures per pass. The rail logged two retirements with 8,039,080 idle bytes left. Pinned ground layers stay separate. Pressure can release the inactive relief group. The Java fixture verifies refcounts, blocked retirement, pressure and reuse boundaries with a deletion stub. It is not a driver memory measurement.
* Previous jump phase could start at .998 before the first vertical step. Start at zero and interpolate the jump clip with the same lag as body elevation. Mount and seated player now use a shared cycle through rest and movement. Host fixtures passed at 5/10/24/30/60/90/120 Hz. Tests use flat support. Simulation speed and collisions are unchanged.
* 60 seeded outcomes (30 wins, 30 losses), 20 mounted gate checks, 10,000 bounded prefetch plans, Android motion, entry, landing, stairs, inventory, actions, mounts and restart. Universal package 175,487,694 bytes, ARMv7/ARM64/x86_64 timing libraries, SHA256 cf1ea941c2aabb0b6b8c42d1ed95fb68a7a92c42d381b23461988923dee6c8ae.

| Same-job software emulator | 6e9a08d control | 43d9463 |
|---|---:|---:|
| District presentations/s and p95/p99 bins ms | 14.708 / 150 / 200 | 15.731 / 142 / 200 |
| Orchard presentations/s and p95/p99 bins ms | 18.238 / 142 / 150 | 18.530 / 130 / 200 |
| Rail p50/p95/p99 ms | 38.95 / 109.07 / 145.98 | 37.63 / 99.55 / 134.28 |
| Rail 1% low Hz and gaps above 50 ms | 5.75 / 37.10% | 6.79 / 35.02% |
| Highest sampled rail PSS KiB | 96,383 | 103,156 |
| Chunk p95 and integration p99 ms | 699.701 / 0.233 | 963.851 / 0.142 |

Matched CELL_REQUEST to CELL_WAIT by numeric cell in rail order. Candidate readiness including queue-to-use p95 was 248.8 ms for 17 warm and 1,065 ms for 60 demand requests, maximum demand 1,243.4 ms. The latter includes initial loads. Retain existing 1.25 s speed term, 24 m cap per axis and serial decoder pending evidence of missed ordinary movement deadlines. No causal speedup claimed. More sampled PSS, slower chunk p95 and worse orchard p99 remain concerns.

**NEEDS PHONE TEST** · Presentation timing, actual GPU memory, thermal response, perceived gait, audible playback and two-device networking. No device changes.

**NOT DONE** · No new 30-minute soak on this revision. Outstanding sustained pacing, comprehensive material and pose coverage, real pressure/context-loss and persistent fault tests, and isolated LAN acceptance. The disposable emulator rejected the old-to-new update and retained its preference. Original signing identity unavailable. No replacement key or compatible upgrade.

### 7a6aabe — controlled asset and gait trial, not promoted

**VERIFIED** · [Integrated run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53077724822) · [Android screenshots, recordings and raw timing data](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53077724822/artifacts/18380093175). Keep 43d9463 preferred and cb0ff12 available. Same-job control is now exactly 43d9463. Unchanged presets, source textures, camera, physics, draw distances and worker counts. The trial reads assets into one destination when the stream length hint is exact, retaining a short-read fallback. The outgoing gait continues sampling the matched support phase during uninterrupted player walk/run changes. A synthetic check covered short reads, incorrect hints and phase wrap.

* The software emulator sustained 1,805 seconds, 11 rounds and 11 landings, no detected game ANR or crash. Sixteen dumpsys TOTAL PSS samples ranged from 73,283 to 88,985 KiB. This soak covers the recovery and animation changes plus the trial. It is not a separate soak of the exact control binary.
* Passed mask corruption and both shader fallback injections, motion and trim fixtures, 60 seeded outcomes, 20 mounted gate checks, entry, stairs, actions, vehicles and restart. Reviewed the paired orchard, mill and foot recordings, materials, recovery and soak frames. The visuals do not establish an obvious improvement in naturalness. Steady loaded-foot median drift, excluding transitions, was 0.69/0.39 cm per metre walk/run versus 0.69/0.40 control. At the reduced cadence it was 0.77/0.39 versus 0.53/0.33 with few eligible pairs.
* Universal ABI verification, 175,487,694 bytes, internal SHA256 38b71d87444530dd56a37fc1209f75fab2c1456a85d9283537929f73a72cdd7f. Disposable upgrade rejected and stored preference survived.

| Same seeded routes | 43d9463 control | 7a6aabe experiment |
|---|---:|---:|
| District presentations/s, p95/p99 bins ms | 18.010, 122/146 | 17.794, 122/130 |
| Orchard presentations/s, p95/p99 bins ms | 20.724, 110/150 | 19.934, 118/138 |
| Rail presentations/s, p50/95/99 ms | 24.55, 37.07/89.99/118.00 | 24.58, 37.49/88.60/124.63 |
| Rail 1% low Hz, over 50 ms | 6.90, 27.60% | 7.09, 28.01% |
| Rail peak sampled PSS KiB | 95,383 | 92,495 |
| Chunk p95 ms, samples | 540.331, 45 | 922.297, 49 |
| Integration p99 ms | 0.295 | 0.313 |

**Decision** · Mixed results and different completion samples preclude attributing a speedup to the reader. Warm CELL_WAIT p95 208 → 219 ms, demand 876 → 950 ms. Inspect CELL_SPLIT for 235, 255 and 214 on the candidate. Slot waits were 100, 168 and 196 ms. Cell 215 spent 956 ms before dispatch, about 1 ms reading and 11 ms on texture work. Earlier demand transfers occupied the queue. The five slowest cells in the previous run averaged 928 ms before dispatch. Separate startup and forced route jumps from continuous movement before changing scheduling.

Production Residency.move tested on a host fixture with both axis signs, forward and reverse gaze, 10/20/30/60 Hz, cardinal and diagonal approaches. At 15 m/s the band engages 2.23–2.32 s before an axial crossing and 2.81–3.30 s before a diagonal crossing. At cruise 52.22 m/s it gives 0.66 and 0.85–0.94 s respectively. The guided and manual Android routes had 6 and 14 cached changes respectively after the initial cold entry, no additional uncached centre cells. This says nothing about readiness of every peripheral object. Keep the 1.25 s velocity factor and 24 m cap. No evidence to justify another thread or wider preload.

**NEEDS PHONE TEST** · ARM timing, actual GPU residency, sustained heat, physical gestures and audible output. No two-phone LAN result.

**NOT DONE** · Stable 30/60 FPS, full material and pose acceptance, guaranteed peripheral coverage, real device pressure and context loss, LAN integration and compatible signing. Matching all 77 CELL_SPLIT rows by numeric ID and occurrence gives a median preparation delta of +16.9 ms. Median read delta rounded to 0.0 ms, staging excluding fences +9.2 ms. Cell 235 waited 0 → 100 ms for a slot and 37 → 172 ms to start staging. Cell 255 waited 37 → 168 ms for a slot and 1 → 205 ms to start staging. Early backpressure in that burst propagated to 215. Test staged work and fence timing separately on hardware before changing concurrency. No release or key change.

### e10381d — keep terrain masks on the transfer worker

**VERIFIED** · [Android run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53086915088) and [four trace files and street captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53086915088/artifacts/18382867580). Restored 43d9463 reader and gait behavior. 7a6aabe remains a soaked experiment. The release path keeps the existing transfer owner. Only a profile fixture with splitMasks explicitly set leaves mask pixels for the render thread to upload in 128 KiB slices. Geometry stays with the serial EGL worker. No new thread, queue expansion, graphics tier, control, simulation or collision change.

Two opposite-order pairs on disposable emulator boots. Each row runs the same six-region rail. Timing bins below use the CI nearest-rank calculation for integration and chunk maxima. Rail Hz uses positive distinct presentation intervals within phases. Wait p95 uses interpolated percentiles on 55 demand requests common to all four traces by cell ID, occurrence and request kind.

| Mode | Rail Hz | Integration p99 ms | Frames over 8 ms integration | Chunk p95 ms | Ready to use p95 ms | Peak sampled PSS KiB |
|---|---:|---:|---:|---:|---:|---:|
| Worker A | 15.87 | 0.187 | 0 | 1319.7 | 163.9 | 95268 |
| Split A | 15.83 | 48.054 | 29 | 1426.8 | 520.7 | 90416 |
| Split B | 15.67 | 77.936 | 42 | 1401.5 | 526.0 | 108095 |
| Worker B | 15.89 | 0.328 | 1 | 1026.1 | 161.5 | 96124 |

The worker's texture stage p95 fell from 81/72 to 8/0.6 ms but work moved onto the frame path. A budget check between slices cannot interrupt a blocked GL call. Reject split ownership. Geometry stage p95 was 90–118 ms, flush 82–100 ms and sync wait 72–83 ms across these runs. These are wall-clock observations, not GPU timings. All four traces showed zero demand requests with a warm name outstanding (61 demand requests per run). No invalid generation events observed. Generation checks still protect context turnover. There is no evidence here to increase worker count or add speculative cancellation. Current two permits, bounded three-entry completion queue, demand-first ordering and idle-only texture retirement remain.

Reviewed all four 960 × 540 street captures. Mean absolute RGB difference 0.37/255 in each pair versus 0.32 between worker captures. No visible benefit to the split. Against pinned 43d9463, the restored default district measured 10.146 vs 10.314 presentations/s and orchard 12.545 vs 12.618, identical p95 bins 250 and 200 ms. No throughput win. Recovery faults, 60 seeded outcomes, 20 gate checks, 10,000 residency plans, phase and trim tests, gameplay and signed universal packaging passed. Internal package 175,487,694 bytes, SHA256 b1cc7ecedab5e9ec0031935351c59ce853692dc61762995416353cd12c944d7b.

**NEEDS PHONE TEST** · Actual driver contention, ARM pacing, thermal and audio behavior, real memory pressure and two-phone networking. **NOT DONE** · Sustained pacing target, final appearance and motion review, full material coverage, LAN integration and original signature compatibility. Previous 1,805 s soak belongs to 7a6aabe. No new soak, key change or publication here. Preserve 43d9463 as preferred.

### e497d30 — bounded mare study

The existing mesh has a nearly straight jaw line in pasture.png. Updated the original equine.fit bind-space contour under the cheek and muzzle, with matching bridle displacement and coat shading. No additional geometry, images, shader changes or game logic changes. The split mask experiment remains restricted to diagnostics.

**Host checks** · Mare.glb git blob 58db3f44601895197253244229cc0e6b0f7f10c6. Paired side and oblique projections of the same five fitted surfaces show a fuller cheek and rounder muzzle. No newly collapsed or reversed triangles in the 12,820 tested triangles. Compared skinning using the mobile bake transforms and hoof curves at 50 Rest, 33 Trot and 33 Walk samples. Every tested vertex at or below bind height 1.18 m was identical after skinning. Maximum increase in the forward extent of any tested surface was below 0.002 m. Gate clearance remains a separate mandatory test.

[Integrated Android job](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53094193677) started. Compare mare-side.png, pasture.png and gait-0.mp4 to run 53086915088 before selection. Keep 43d9463 preferred pending review. No new hardware, LAN, signing or release claims.

### Reverse travel and mare review • a7c632fd4f1f83f677c2f3679f9250ba2cd8ad17

**VERIFIED on hosted x86_64 software graphics** [Mare run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53094193677) and [integrated run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53101111747) passed. Preserve 43d9463 as timing fallback. No upload-path, simulation speed, resolution or hitbox changes. The first motion run caught an incomplete standalone PhaseCheck fixture. The corrected fixture supplies yaw, aim and math overloads and retains its assertions.

* Compared pasture.png against 53086915088 and sampled both gait-0.mp4 gate rides. The fuller muzzle and cheek are readable side-on, subtle behind the rider. Retain as a modest silhouette improvement. No new human mesh or claim of realistic animal motion.
* Locked-camera backward movement previously played a forward stride. Signed projected displacement selects reverse playback with hysteresis and wrap-safe contact counting. Test-only forwardReplay retains the prior direction for comparison. The Android launcher replay at Medium covered z −186 to −176.405 at x −350. Median world-space shoe-centroid movement during the Walk contact window fell from 200.19 cm/m (58 pairs) to 0.91 (68). This uses skinned vertices at full blend, excluding swing. It does not prove full gait quality. [Capture archive](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53101111747/artifacts/18388781373) includes reverse-step-{true,false}.txt and PNG, shoulder-motion, pasture and mounted footage. The close view crops shoes. No paired reverse sprint or diagonal claim.
* 54 cadence runs plus reverse checks at 5/15/30/60/120 Hz, 60 full simulations (30 wins, 30 losses), gate/mount, landing, stairs, restart, recovery and benchmark checks passed. Trial PSS samples 76,906–94,063 KiB. No new sustained 30-minute run.
* Paired control → candidate moving 13.045 → 12.783 presents/s, gap bins p50/95/99 66/200/250 → 74/200/200 ms. Orchard 15.975 → 15.965, 48/150/200 → 62/142/200. Resource integration p99 0.807 → 0.385 ms with one candidate spike to 9.485. Chunk p95 1067 → 1106 ms (50 vs 53 requests). No throughput win. Keep the stable runtime and earlier fallback.

**NEEDS PHONE TEST** ARM presentation, sustained RAM/thermal stability, input and audible output. **NOT DONE** Lateral foot contact, blended extremes, full human/animal realism, stable 30/60, two-device LAN and compatible in-place upgrade. Original 0.11 signing identity unavailable. No replacement key, owner data changes or release.

### Shoulder-view side steps • f1cba1f1afceb208bffc78e9265f0a04a7457a1c

**VERIFIED** [Android run 53107970570](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53107970570) on a hosted software emulator. [Captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53107970570/artifacts/18390479142) include side-step-{true,false}.mp4/PNG/txt. True replays the old forward cycle. False uses a baked lateral leg layer with a two-segment knee solve, signed lateral travel and direction hysteresis. Uses existing licensed body and Walk source. No runtime IK pass, changes to camera, collision, control speed or resolution. The initial extracted layer fixture lacked the new flag and was corrected before the green run.

* Paired launcher replays at Medium, same left/right input sequence. Videos sampled across the reversal show the existing shoulder view and upper-body carry intact. Shoes are outside the normal camera crop. Use the vertex logs for evidence of ground contact. 29 and 31 old-process lines survived log clearing. Reanalysis with 80efd43 filtered to the last PID (118 samples per arm). Median Walk support drift 141.31 → 0.03 cm/m over 35 → 34 pairs. Reverse 200.16 → 0.72 cm/m (44 → 47). This measures horizontal centroids inside stance windows only. No all-pose claim.
* Six lateral direction/cadence checks plus existing movement tests, 60 full matches (30 wins / 30 losses), gate mounts, landing, stairs, restart, recovery and benchmark passed. Universal check 175,700,686 bytes. Trial PSS sample range 76,927–95,019 KiB.
* Paired control → revision moving 10.441 → 10.713 presents/s, histogram p50/95/99 82/250/250 → 86/200/400 ms. Orchard 13.171 → 13.048, 78/200/200 → 74/200/200. Integration p99 0.517 → 0.239 ms. Chunk p95 976 → 1249 ms. Comparing the last CELL_SPLIT sample by ID for 13 shared cells, median dispatch 184 → 312 ms, texture work 10.83 → 11.17 ms. Cell 167 dispatch alone took 1358 → 1803 ms. Inspect preceding transfer occupancy on that approach before changing scheduler. Keep a7c632f and 43d9463 available. No pacing win or causal attribution to the new clip.

**NEEDS PHONE TEST** ARM frame delivery, RAM, heat, audible sound and touch. **NOT DONE** Side sprint/crouch, mixed diagonals and extreme transitions, human proportion revision, repeat sustained soak, two-phone LAN and same-certificate upgrade. Original 0.11 key unavailable. No signing change, release or owner install.

### Diagonal support and Courier fit • ef0a46ba4c3612ed7c627ad52cf5a80b2340bfc9

**VERIFIED** [Android CI 53115142461](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53115142461) passed. [Paired evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53115142461/artifacts/18393434630) includes diag-step-{true,false}.mp4/PNG/txt, portrait and shoulder-motion. Reviewed at matching resolution against f1cba1f. Existing licensed adult character now has fitted shoulders and waist and a narrower back hair profile. All 8,684 bind triangles retained orientation. This is a modest silhouette refinement. The left/right Walk and Run leg layers preserve upper body sockets, collision and camera. No new source character.
* Medium replay with mirrored diagonal inputs and a sprint transition. Full-blend Walk contact median shoe travel 76.15 → 0.14 cm/m (23 → 20 intervals). Run 76.22 → 2.31 (7 → 5 intervals, preliminary). Existing reverse 200.24 → 0.67. Review of sampled video confirms the shoulder view and item remain readable through the turn. Feet are outside frame and measured using skinning telemetry. No proof for every heading or transition.
* 60 simulations, 30 wins and 30 losses, motion, mounts, stairs, recovery, landing and restart passed. Universal check 176,540,366 bytes. Sampled trial PSS 83,624–97,385 KiB. Software emulator moving 12.41 → 12.842 presents/s, gap histogram p50/95/99 78/200/250 → 74/200/200 ms. Orchard 15.451 → 15.574, 66/118/200 → 66/130/200. No reliable pacing gain. Chunk p95 1001 → 1169 ms. Integration p99 0.469 → 0.489 ms.
* Nine direct cell tasks per side. Max queue 1069 → 1559 ms at cell 167, after ground, dawn, 166, courier, Continuity and four neighbours. Treatment decode queue max 4.47 ms (5 tasks), stage queue max 0.33 ms (4). Small samples. Next isolate cold startup from steady traversal and test deferred lobby-only work against time to usable first frame. No unsupported rescheduling.
* Fast iteration: python3 quick_review.py PATH_TO_EXTRACTED_PREVIEW from source root passed locally in 1.68 s against this archive. Runs current syntax and host recovery tests plus archived traces. Batch related changes, run relevant local pose and art checks first, then Android regression and sustained soak at integrated checkpoints. Archived traces cannot verify changed runtime code.

**NEEDS PHONE TEST** Physical ARM pacing, memory, heat, input, audible playback. **NOT DONE** Full animation and interaction clearance, sprint in all directions, new 30-minute soak, two-device LAN, same-certificate upgrade (0.11 key unavailable). Preserve earlier movement and timing fallbacks. No release, signing change or device action.

### Offline integration • 5409772c286dd368bfc4a43e04c826702a5c1800

**VERIFIED** [Android run 53121995720, attempt 2](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53121995720/attempts/2) passed. First attempt lost ADB during motion testing and the AVD showed a new boot. Cause unresolved. Retried the same code and assertions on the isolated runner. 60 simulated matches (30 wins, 30 losses), 54 cadence checks, gate rides, stairs, landing, movement and restart passed. Soak 1,805 s, 13 rounds, 12 landings, empty soak-errors.txt, 16 sampled TOTAL PSS readings 72,231–94,690 KiB. Separate route PSS reached 112,137 KiB. Verified universal 176,667,342-byte package with DEX and timing libraries for ARMv7, ARM64 and x86_64. Only x86_64 software graphics exercised here.

* [Gameplay evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53121995720/artifacts/18399382434). Compared mare-side.png with [ef0a46b](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53115142461/artifacts/18393434630). Folded indigo window shades with a contrasting hem are visible over the shutters, clear of the centre door. Street 1 alone is a poor angle to judge this addition. Reused matte texture and existing batches. No resolution or gameplay change.
* Existing decoder overlaps one CPU portrait read on eligible cold starts. No new GL pass or render-thread transfer. Run python3 launch_review.py OLD_PREVIEW_DIR NEW_PREVIEW_DIR for the paired archive review. 46 distinct matched captures across separate CI runs. Median cell 167 wait 1098.0 → 1047.4 ms, first cell request to ENTER_AT 1345.5 → 1250.0 ms, to FRAME_OK 1670.5 → 1634.0 ms. The latter is a render marker, not a display timestamp. Single route queue still 1147 ms versus 948 for the same-run control. Modest mixed results only.
* Same-run control → candidate moving 13.084 → 13.056 presents/s, gap bins p50/95/99 66/200/250 → 70/200/250 ms. Orchard 15.477 → 16.063, 58/150/200 → 66/102/200. Chunk p95 1103 → 1007 ms. Integration p99 0.469 → 0.245 ms, over 8 ms 1 → 0. Preserve ef0a46b and 43d9463. No established throughput improvement.
* Local bake verified 11 distinct non-silent mono 24 kHz PCM effects. Emulator FOLEY_READY and positive stream IDs for cues 0,1,3–10. No stream evidence for cue 2 in the job log. Audio quality is not established by stream allocation.

**NEEDS PHONE TEST** ARM startup, actual display cadence, thermal stability, touch and audible playback. **NOT DONE** Full pose and camera clearance, realistic art across every location, consistently low frame gaps, same-key 0.11 upgrade (original runner key unavailable). No owner device action, replacement key or release. LAN postponed and excluded from offline acceptance.

### Offline acting and audio integration • 3ae5062dc940fef3ae45ee60c2dc368d5f78e175

**VERIFIED** [Android CI attempt 2](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53134998964/attempts/2). Attempt 1 lost ADB after the merchant fixture with emulator EGL errors, exit 255. Root cause unconfirmed. Unmodified retry passed 60 seeded matches (30 wins and 30 losses), 54 cadence cases, gates, stairs, mounts, drop, restart, recovery and a 1,802-second soak (13 rounds, 12 landings). Empty soak-errors.txt. Sampled soak PSS 73,221–93,097 KiB, separate route sample up to 109,129 KiB. Universal GLES3 package 176,724,686 bytes with ARMv7, ARM64 and emulator timing libraries. Only x86_64 software rendering exercised.

* Original offline acting.py curves layer chest and neck movement through the hand and socket hierarchy. Distinct motion timing for five clips, earlier glide unfolding and eased touchdown. Bow exchange fixed at 32/49, sound moved from impact to the release event 270 ms earlier. Added cancellation and single-event assertions. Tested the unarmed cue by tapping the existing holster and primary controls. All 11 cues returned positive SoundPool stream IDs, which does not prove speaker output.
* Existing mare head motion now lags stride. Tusker ears and trunk have staggered cycles. Contoured haunches and forehead passed 6,778 bind-triangle orientation tests and unchanged foot geometry below 0.72 m. No new source assets or resolution changes.
* [Playback evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53134998964/artifacts/18405165533) compared with [5409772](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53121995720/artifacts/18399382434). Reviewed action-3.mp4, drop.mp4, ride-1.png and touchdown.png. More distinct upper-body draw and recovery, earlier leg extension. Rear-view Tusker change subtle. Videos are not phase locked. Bow and alternate, both meshes and both camera states, 50 samples each, zero edge/panel flags in projection checks. No guarantee during all obstruction or blended poses.
* Control → experiment moving 10.515 → 10.764 presents/s (gap bins 86/200/300 → 86/200/250 ms), orchard 13.075 → 12.457 (78/200/250 → 66/200/250). Integration p99 0.254 → 0.628 ms, one 10.193 ms spike. Chunk p95 1164 → 1200 ms. Cold cell 167 queue 1245 → 1499 ms while live decode queue max 2.89 ms. Across separate runs 46 matching captures vs 5409772 first frame marker median 1634 → 2055 ms. Even the unchanged control slowed substantially across runners. No proven pacing gain. Preserve 5409772 as preferred fallback. Recheck matched timing before promoting.

**NEEDS PHONE TEST** Actual ARM display cadence, thermal performance, memory pressure, touch response and speaker playback. **NOT DONE** Consistent 30/60, full visual realism, all-pose clearance, same-key upgrade from 0.11 (original signing key unavailable). No replacement key or owner data changes. LAN postponed, outside offline acceptance. No release.

## Offline renderer selection — d85f826 (internal)

### VERIFIED
[Four-path experiment](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53147882488) at 0ae7d02, [captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53147882488/artifacts/18409337323). Same binary and seeded joystick paths, A order baseline/cache/both/sky, B reversed. SurfaceFlinger software emulator presents/s, A/B pairs.

|Path|Town|Orchard|
|---|---|---|
|Original|13.046/13.247|15.366/15.859|
|Input reuse|13.990/13.270|16.339/15.818|
|Both|13.298/13.048|15.285/15.310|
|Alternate sky|13.152/13.097|15.766/15.200|

Retain per-program material input reuse only. Last five sampled windows, tracked uploads/frame town 345/348 to 30/29, orchard 195/177 to 33/33. 40,000 state assertions. Town GL thread CPU averages 5169/4056 to 4696/3139 us, orchard 5824/2227 to 2637/3548 us. Baseline/cache starting captures mean absolute channel differences 0.33/0.34 town, 0/0.20 orchard on 0–255 scale. No obvious detail loss. Same resolution, assets, draws and collision policy. Alternate horizon now explicit profiling only. Town p95 gap stayed in 200 ms bin. Orchard p95 bins 200/142 to 142/200 ms. No reliable whole-frame gain established.

[Selected integrated check](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53159517582) and [preview](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53159517582/artifacts/18416433012). Attempt one failed awaiting standing after crouch. Unchanged fresh emulator retry confirmed LOW_POSE false, 60 simulated matches (30 wins/30 losses), Android traversal and 1801 s soak with 12 landings across 12 rounds. Sampled soak PSS 72936–90952 KiB. Universal DEX APK 175487694 bytes. Orchard, on-foot and mounted frames reviewed. Older workflow control vs selected moving 14.593→14.684, orchard 17.699→17.698 presents/s. Chunk p95 923→788 ms, integration p99 0.903→0.309 ms but one 48.37 ms outlier. Route PSS sample maximum 93301→106650 KiB. These different-revision results cannot attribute gains to caching.

### NEEDS PHONE TEST
ARM timing, sustained memory, input reliability, thermal behavior and audible playback. No handset changes.

### NOT DONE
First missed stand event unexplained. No demonstrated major pacing improvement, complete contact/asset realism or stable hardware FPS. Preserve 5409772 and 3ae5062. No artwork changed in the controlled comparison. Original signing key unavailable for upgrade, no replacement authorized. LAN postponed. No release.

## Integrated offline verification — bf82e4f (internal only)

### VERIFIED
[Attribution run 7023128](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53177181684) reproduced a 53.449 ms staged-cell outlier (254), 53.267 ms within the diagnostic block, 139 microseconds thread CPU. The earlier 48 ms event had no such split and cannot be attributed conclusively. Timestamp before enqueue, bounded 32-entry profiling queue, no waiting for logcat on the render thread for these cell diagnostics. No gameplay-path texture change.

[Selected run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53188487916), [evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53188487916/artifacts/18425836275). Across separate hosted software emulator jobs integration p99/max 0.515/53.469 → 0.501/4.418 ms, 0/720 above 8 ms on selected route, all 40 rail samples report zero logs dropped. Chunk p95 1014.710 → 778.898 ms. Moving 13.089 → 13.262 presentations/s, orchard 16.790 → 16.159, orchard p95 bin worsened 98 → 146 ms. No general speedup established. Same-job older control moving 13.084, orchard 16.191. Retain timing fallback.

Both jobs passed the mandatory crouch then stand taps before long live traversal, jump, Android regression and sustained soak. This isolates the assertion from late match termination, without proof of the earlier failure cause. Selected 60 simulations, 30 wins/30 losses, soak 1803 s, 13 rounds and 13 landings, sampled soak PSS 73437–93167 KiB. Universal GLES3 DEX package 175487694 bytes. Reviewed actual mounted, landing, bow and settlement views. The frame named glide already shows grounded play, so it cannot establish deployment quality.

### NEEDS PHONE TEST
ARM frame pacing, sustained memory, audio playback, touch reliability. Original update certificate unavailable. No phone installation or key change.

### NOT DONE
No 30/60 FPS acceptance, guaranteed stutter removal, verified late-match input fix or new art in this instrumentation pass. Landing timing needs state-locked capture, close bow overlap and human/animal motion remain visual review items. Preserve d85f826 and 5409772. LAN postponed. No release.

## Offline flight and mounted motion — de34ee4 (internal candidate)

### VERIFIED
[Android integration](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53199921346) and [game captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53199921346/artifacts/18429796020). Added a smooth final flare between 4.5 and 1.5 m with existing terminal limits, pilot counterbank, ground cue, and gait-linked saddle movement. The compact flight panel under the map frees the canopy silhouette. Reviewed ferry, deployment at 27 m, glide at 16 m, touchdown, mare-side and bow frames and sampled drop.mp4. Three entry tests reached LANDED alive=80. Both posture events, scripted traversal, restart and 60 simulated matches (30 wins, 30 losses) passed. Sustained 1802 s, 14 rounds, 14 landings, sampled PSS 71687–94328 KiB. GLES3 universal DEX QA package 175487694 bytes. Resolution tiers preserved. bf82e4f retained.

Software emulator control → candidate moving 17.506 → 17.490 presents/s (p95 gap bin 118 → 122 ms), orchard 20.950 → 20.824 (106 → 114 ms). No speedup claimed. Chunk preparation p95 758 → 616 ms. Three of 857 integration samples exceeded 8 ms. Staged cells 228/313/209 spent 10.047/20.074/10.722 ms in profiled dispatch with 51/79/61 microseconds total thread CPU. Off-thread logging does not eliminate wall-time outliers in profiling. No evidence implicating asset decoding in those three events.

### NEEDS PHONE TEST
ARM startup, touch feel, frame pacing, sustained native and graphics memory, audible cues and heat. No actual phone installation or data changes.

### NOT DONE
No guaranteed 30/60 FPS, no exact visual parity to concepts. Horse and human geometry unchanged in this motion pass, mane, face detail and vegetation still visibly simplified. No exhaustive contact/obstruction validation. Original signing identity unavailable for in-place update. No replacement key or release. LAN deferred.

## Courier and mare art integration — 5cea749 (internal, de34ee4 retained)

### VERIFIED
[Android CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53222355395), [capture archive](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53222355395/artifacts/18439275310). Original offline mesh additions on existing licensed bases. Existing atlas, joint and batch layouts retained. Padded jacket back and gathered waist, storm cape with retaining bands and leather pocket seams. Sculpted mare shoulder and haunch, bias quilt albedo, hanging indigo skirt and curved leather panels with bronze bosses. No new third-party material. Local body fit maximum displacement from source 16.8 mm, boot vertices unchanged. Pack 2956 triangles, combined mane and skirts 872, cloth 576. Finite coordinates, valid indices and normalized added weights checked. Compared de34ee4 and current match.png, mare-side.png, pitch-bow-true-mid.png. Roll and saddle trim readable, no obvious new overlap in those views. No collision, resolution or animation state changes.

Earlier attempts timed out on late jump then pause after map. Verified jump before sprint, map open/close and pause/restart on a separate fresh live round with in-process reset to 80 alive. Does not establish that late inputs can never fail. 60 matches, 30 wins/30 losses. Soak 1803 s, 12 landings in 12 rounds, PSS samples 75537–96220 KiB. Candidate 176786126 bytes, SHA256 68dd13dee94eb37c151dc1a170ea5f12c96984d1de998bba78b20c43bb23e047. Same-job older performance control → candidate software presents/s moving 14.905 → 13.918 (p95 150 → 200 ms bin), orchard 16.871 → 17.668 (150 → 134 ms). Chunk p95 794 → 593 ms. Integration p99 1.033 ms, max 22.384. Moving trend adverse; no performance promotion or causal attribution to assets.

Six feature frames reviewed: instanced repeated vegetation, selected surface relief, water mirror, glow, mist and grade. Selective packed relief remains partial PBR. New fabric highlights and metal colour are baked art, not additional PBR maps. Water reflection is selective. Bloom and grading are optional. Haze is an approximation, not full volumetric transport. Screens alone do not establish hardware pass cost or broad scene coverage.

### NEEDS PHONE TEST
Physical ARM frame pacing, memory, audio, input and sustained stability. Original signing identity unavailable, no in-place upgrade established.

### NOT DONE
No new human or animal base topology or complete pose intersection certification, no photorealism claim. Further work needed on moving pacing and close clearance. No key replacement, release, merge or LAN.

## Offline material integration — a8c883f

### VERIFIED
[CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53232771331), [screens and clips](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53232771331/artifacts/18443117958). Internal universal GLES3 DEX package 177093496 bytes, SHA256 f23e67e5a840a9506cb0c13b28dd780c80b79a7991a0de96e77e43c0d1b0e994. Preserves 5cea749 and de34ee4. Original pack and quilt normal XY, occlusion and roughness chains bring relief list from 12 to 14. Nine levels each, 699048 additional texel bytes when resident. High + surfaces confirmed CLOTH_DETAIL courier and Mare. Low 450 and Medium 540 keep baked cloth. High 720 keeps fallback. No resolution reduction. Air toggle replaces artificial stripes with four directional screen depth checks during quarter-scale eight-step integration. Depth-aware upsample retained.

Instancing, selected material relief, water mirror, glow, air and grading remain separate controls with captures. Compared wetLand and mist frames with 5cea749. Subtle change at gameplay distance. Inspected saddle-detail, close bow and sampled action-3 video. No gross HUD clipping in samples. Simulations 30 wins/30 losses, jump, live restart with 80 alive, 1802 seconds and 12 landings in 12 rounds, soak PSS 72746–91156 KiB sampled.

Older same-job control → candidate software presents/s moving 11.691 → 12.325 (p95 bin 200 both), orchard 15.895 → 15.505 (110 → 122 ms). Chunk p95 851 → 885 ms, integration maximum 7.467 ms, 0/692 above 8 ms. Previous art run last five town samples median 116 draws both, 84332 → 87244 triangles, GL thread CPU 2129 → 2417 microseconds, submission wall 4961 → 3501 microseconds. Direction of moving throughput changed between jobs, no stable speedup or isolated causal evidence for removing art.

### NEEDS PHONE TEST
ARM performance and memory, audible playback, sustained thermals and touch. No in-place signing compatibility or device change.

### NOT DONE
Surface coverage remains selective, not measured full-scene PBR. Screen-space shafts cannot see off-camera blockers. Sampled action checks do not certify all poses. No stable hardware FPS claim.
Final packaging only (explicitly deferred): label Ranbhoomi, original adaptive and legacy launcher icons, verify actual launcher and preserve game.dhara applicationId. Original key unavailable, no replacement authorized. No LAN, release or merge.

## Integrated offline QA — 95c963098bb0445ce23371021168126652d6570a

### VERIFIED
[Run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53244066892), [captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53244066892/artifacts/18447741655). QA artifact 18447722718. 177196819 bytes, SHA256 6d1c0fbb447d11371718de9adacfa1b7b657315591ce73883aeb6362b6bf8e58. Ranbhoomi app label, original sunrise gate icon, legacy/adaptive resources, game.dhara unchanged, launcher query and explicit MAIN/LAUNCHER startup on Android emulator. Reviewed actual app drawer, lobby, canopy, saddle, close bow and town captures. The lobby retains DHARA valley title and CI filename remains Dhara.apk. Signature verification, universal DEX, GLES3, timing library ARMv7/ARM64/x86_64 and permission guard passed. Existing 450/540/720 choices retained. 60 matches, reset with 80 alive, 1801 seconds soak, 12 rounds/landings, sampled soak PSS 71809–89781 KiB. High fabric bindings confirmed.

Earlier moving trace median last five samples 3099 us GL thread CPU and 6 us upload. Added a last-use window depth discard hint on direct frames only. No colour, cached depth or optical depth discard. Same-job old control vs candidate software presents/s moving 10.850 → 10.352, orchard 13.047 → 13.248, both p95 bins 200 ms. Chunk p95 1149 → 1070 ms, 0/578 integrations above 8 ms, maximum 5.131 ms. No evidence of a whole-frame win. Preserve a8c883f as fallback. 

### NEEDS PHONE TEST
Physical performance and bandwidth, thermal stability, audio, touch and vendor icon masking. Emulator cannot settle these.

### NOT DONE
No demonstrated target frame rate, complete material coverage or full volumetric shadows. Canopy view can still intersect foliage. Previous installation signing certificate unavailable, no safe in-place upgrade verified. QA signing only. No release, key replacement, main merge or LAN.

## Selection decision — keep 95c9630

[7aff641 experiment](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53254272595) and [captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53254272595/artifacts/18452001120). Attempted a glide-only dither over foreground tree crown fragments in the camera corridor. Local 40,000 state checks and finite camera projection sweep passed. Android regression, 60 matches and 1805 s soak (12 rounds, 11 landings) passed. Video sampled at 2 Hz. The trial landed on an open slope, while 95c9630 passed through dense foliage. Different jump positions preclude confirming improved clearance. A deterministic tree-lined descent with the same jump tick and heading is required before selecting this experiment.

Same-job older control → experiment software presents/s moving 10.072 → 10.028 (p95 bins 200 → 200), orchard 13.226 → 13.116 (p95 200 → 134 but p99 200 → 300). Integration 2/561 above 8 ms versus 0/578 in separate 95c9630 run. Chunk p95 1212 ms versus 1070 in that prior run. These are not paired proof of a regression or improvement.

Prior selected route 578 rail samples had median render-thread CPU 0.673 ms and integration 0.004 ms against ~110 ms median recorded timestamp separation. The latter is not isolated GPU time. Software presentation and scheduling dominate the observed gap. No support for weakening visual quality or changing CPU streaming policy to address it. Hardware trace needed to separate GPU execution from presentation and compositor delays.

VERIFIED / retain 95c963098bb0445ce23371021168126652d6570a package and evidence in previous entry. NEEDS PHONE TEST / performance, thermal, audio and touch. NOT DONE / reliable foliage clearance proof, target frame pacing and safe upgrade with missing original key. No release or replacement signing identity.

## Offline selection audit — 95c9630 retained, LAN deferred

Re-downloaded artifact 18447722718 and hashed the extracted Dhara.apk against the run digest. Exact match, 177196819 bytes. Keep 95c963098bb0445ce23371021168126652d6570a, not unproven glide branch HEAD. No new package or change to signing.

### Phase 0 — measured
Recomputed paired six-phase rail from [raw preview files](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53244066892/artifacts/18447741655) control-rail.txt and Dhara-rail.txt. Difference unique positive EGL presentation stamps within phase only. Reciprocal mean gap and reciprocal mean slowest ceil(1%) gaps, then percentiles in ms. This is different from single joystick segments.

| Software emulator | intervals | mean Hz | 1% low Hz | p50/p95/p99 ms | >50 ms |
|---|---:|---:|---:|---|---:|
| Same run older control |559|15.84|4.18|50.99/145.45/218.15|294|
| Selected |570|16.21|4.49|50.64/120.28/194.58|295|

Selected render-thread CPU, callback wall and integration p95 6.75/17.33/0.073 ms. Presentation delays dominate observed cadence, without isolation of driver queue, GPU raster and compositor. Prior two paired jobs had p95 116.75→104.47 and 114.09→118.38. No reliable gain from extrapolating across runners. No further renderer switch justified. No matched raw 0.11 vs current hardware trace, per-frame VRAM proof or isolated ARM GPU timestamp record.

### Remaining acceptance
1. Worker preparation, staged publication, tile neighbours, LOD, instancing, ETC2/EAC fallback and recovery exercised. Cannot certify pop-in-free crossings, hard per-frame upload deadline, zero allocations, complete portal occlusion, ASTC or 32-bit sustained memory safety. No blanket quality cut.
2. Presets and captures for vegetation instancing, selected packed material lighting, reduced water reflection, bloom, atmospheric scattering and grading available. Not complete PBR coverage, off-screen volumetric shadowing, universal reflections or verified automatic dynamic scaling.
3. Fixed-step movement, stride blending, grounded poses, shoulder camera and adjustable controls exercised. No full near-foot IK certification, exhaustive clipping test or guarantee of natural motion for every pose. Foliage can obstruct descent.
4. Manual flight, optional guidance, 80 participants, stairs, town, riding, boat, inventory, action HUD, reactions, audio events, seeded outcomes and restart exercised. No exhaustive map path certification, shield/armor independence audit across every loadout, pose-by-pose contact guarantee or audible phone playback confirmation. Realism remains below reference fidelity.
5. LAN excluded by request. Physical 30/60, strict p95 thresholds, thermal soak, real touch and audio remain phone-only. Original signing key unavailable. No verified in-place upgrade, owner data change, replacement key, release or merge.


## Offline integrated art QA • be82bc6 • 2 January

[Android run](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53264979727) · [captures](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53264979727/artifacts/18455567615) · [QA package](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53264979727/artifacts/18456151130). Retain 95c9630 as fallback. No canopy experiment promoted.

**VERIFIED** — 177434472 bytes, SHA-256 b357811800a48b7699c51b944f9ec3ab9631ec752996f143e0ef00c5abc1b7a8. ARMv7/ARM64/x86_64 timing libraries packaged. Android emulator regression passed with 80 alive at restart, 1801 s soak (10 rounds, 9 landings), host simulation 30 wins and 30 losses. Compared match and mounted captures against 95c9630 and reviewed the drape, portrait and bow sequence. Added shaped nape and tail locks, woven elephant cloth and its High relief texture. 15 relief maps generated. High detail activation logged for courier, Mare and Tusker. Exported APK pose check against 95c9630 across courier/travel 1241 frames each, Mare/Rath 116 each and Tusker 83 found finite animated additions and maximum absolute matrix element difference below 0.0000013. Lowest sampled new tail point on the Mare was 0.145 m above local zero at trot. This does not measure all world-space contacts.

Software emulator control → candidate moving 13.268 → 13.055 presentations/s, orchard 15.161 → 15.541. Candidate moving gap bins p50/95/99 74/150/200 ms. Integration p99 0.634 ms, maximum 6.405 ms across 693 samples. Chunk p95 835 → 1038 ms. Peak sampled trial PSS 97138 KiB. Workflow control differs from the visual fallback. No throughput win established.

**NEEDS PHONE TEST** — ARM execution, physical frame pacing and thermals, touch and audible mix.
**NOT DONE** — Reference realism, comprehensive material coverage, all-pose clearance and eliminating streaming delays remain open. Prior phase audit still applies. LAN postponed. Original signing identity unavailable. No compatible update claim, replacement key, release or merge.


## Integrated offline fresh-install QA • 9aaa50270a47dfca84d8a2755be1e1ee3dc50738

[Android CI](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53274816008) · [gameplay evidence](https://github.com/avinashverse6/Ranbhoomi/actions/runs/53274816008/artifacts/18460821487). Retained be82bc6 as fallback.

**VERIFIED** — Ranbhoomi lobby and loading title, Dhara Valley subtitle, original sunburst canopy atlas and skinned courier pocket emblem. No changes to resolution, movement, collisions or controls. Reviewed Android lobby, canopy deployment, touchdown, riding, stair traversal and bow recording. 60 seeded matches (30 wins and 30 losses), restart with 80 alive, 1805 s emulator soak with 10 landings in 10 rounds. Verified universal APK size 178147254 bytes and SHA-256 d38a4566516c177afccc48370464e225e31418ed3163681693c89554e4812326. Contains ARMv7, ARM64 and x86_64 timing libraries. QA signing only, package game.dhara.

Software control → build presentations/s moving 10.681 → 10.615 and orchard 13.056 → 13.357. Moving gap histogram p50/p95/p99 82/250/250 ms, integration p99 5.243 ms (3 of 588 above 8 ms), chunk p95 947 ms, highest sampled trial PSS 109481 KiB. No material throughput improvement established.

**NEEDS PHONE TEST** — Real ARM frame pacing, sustained working set and heat, audio mix and touch. Private fresh-install scope only. Signing fingerprint differs from the legacy build. No existing device data changes or release key.

**NOT DONE** — The prior phase audit still applies, including intermittent foliage overlap on approach, incomplete PBR coverage, reference realism and all-pose contact limits. LAN and follow-on modes excluded.
