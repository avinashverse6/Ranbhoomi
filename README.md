# Ranbhoomi | Monsoon Fort

This offline Unity slice replaces Courtyard Relay. Survive five rival guards. Drag left to run, drag right to orbit and hold Strike near an opponent to attack the nearest visible rival. Desktop controls are WASD, mouse drag and Space. Cross a green remedy below 86 health to recover up to 32 points. Defeated guards drop remedies. Stay inside the shrinking turquoise ring. Last survivor wins.

Pause to cycle the frame cap. Default 30 FPS. Higher Android targets (60, 90, 120) require an evenly divisible active refresh, so some options may be absent. The setting is local and falls back to 30 if refresh changes. Tap the resolution to cycle 432p, 540p (default) or 720p. Caps are requests. Neither sustained frame rate nor the goals of less than 1 GB each for APK and runtime RAM have been measured.

## Retest on the Galaxy M02s

The owner installed and ran [the previous relay](https://github.com/avinashverse6/Ranbhoomi/commit/f542037a463017334c17e7d09153b8868eb84090) at 540p. Reuse that exact manual target after checking free allowance. Select the new branch tip and start one incremental build without clearing the cache. Keep the existing debug key and package guard. If Android reports a signature conflict, stop before deleting local data.

With airplane mode enabled, verify movement, turning and striking simultaneously. Check the armour and terrain for gaps, cover collision, health loss, healing, rivals battling one another and zone damage. Test defeat, restart, victory, background/resume, saved resolution and cap after relaunch. Check heat after three matches. If reporting a problem, include the build number and a screenshot. The short match uses automatic targeting, instant hits, simple patrols and local obstacle avoidance. Crowding, camera clipping and clothing overlap during movement still need device review.

## Art and source

All new art is original project code in Assets/Scripts/Carving.cs and Courtyard.cs plus Assets/Resources/Sandstone.shader. Profile rings form the guard, articulated limbs, fabric, jewellery and fictional sun sigil. The fort uses procedural masonry, vegetation, terrain, contact shading and a generated mipmapped grain texture. No imported models, music, recordings or third-party asset licenses. Unity and its built-in modules retain their applicable Unity terms.

## One manual Android test from a phone

Use Chrome desktop site if the dashboard clips. Only the project owner should sign in. No Epic credentials, Buildkite or local editor needed.

1. Open [Unity Cloud](https://cloud.unity.com/), select your organization and create a project called RanRelay. Check [Personal eligibility](https://unity.com/legal/editor-terms-of-service/software) including the USD 200,000 trailing 12-month financial threshold and [Unity terms](https://unity.com/legal/terms-of-service). Use the official managed service manually. No automated editor activation, agent login or self-hosted Build Server license assumed.
2. Under Development → Build Automation → Configurations choose Get started. Check [DevOps Free](https://docs.unity.com/en-us/devops/pricing/free-plan) and [current allowances](https://unity.com/products). Proceed only on nonmetered Free with at least 40 Windows Micro minutes left. Published allowances include 200 Windows Micro or 100 Linux Micro minutes subject to shared usage. Stop at any payment, card, trial, paid plan or overage prompt. Account availability is unverified.
3. [Connect source](https://docs.unity.com/en-us/build-automation/get-started-with-build-automation/connect-your-version-control-system) manually as public Git using https://github.com/avinashverse6/Ranbhoomi.git without credentials. Select feasibility/unity-armv7 and leave project subfolder empty. Check the latest commit against GitHub before building.
4. [Configure](https://docs.unity.com/en-us/build-automation/basic-build-configuration/overview) Android, [Windows 11 24H2](https://docs.unity.com/en-us/build-automation/reference/supported-platforms-on-each-builder-os), Micro, Unity [6000.3.22f1](https://unity.com/releases/editor/whats-new/6000.3.22f1), [SDK image 36](https://docs.unity.com/en-us/build-automation/reference/available-android-sdk-versions), APK, [auto-generated debug keystore](https://docs.unity.com/en-us/build-automation/sign-build-artifacts/sign-an-android-application). Keep project scenes, no AAB, asset packs, profiler, automatic triggers, schedules or retries. Stop if unavailable.
5. Set timeout to 30 minutes if offered. Start one Build Now, monitor and cancel at 30 minutes if still running. This is a manual limit. Check build history for RAN_RELAY_APK and download the APK from that build only. If it fails, save the first sanitized error. Do not share credentials or full logs.
6. Extract if zipped. In Files allow this install temporarily, then revoke permission. Debug keys can change. Uninstalling a previous org.avinashverse.ranrelay build erases its settings. In airplane mode test landscape launch, simultaneous movement and orbit, sliding along walls, all three resolution options, background/resume, defeat, retry and a win. Record clipping, stutter and heat after three runs.

## Verification

[Unity 6.3 Android requirements](https://docs.unity3d.com/6000.3/Documentation/Manual/system-requirements.html) include ARMv7 NEON and GLES3. This probe targets only ARMv7 IL2CPP, minimum API 25, target 35, JDK 17, [NDK r27c and build tools 36](https://docs.unity3d.com/6000.3/Documentation/Manual/android-supported-dependency-versions.html). Android 12 is API 31. The 30 FPS cap is a target. Editor checks inspect architecture, renderer and the final package for unwanted permissions and native libraries.

Run python3 Tests/SourceCheck.py and dotnet run --project Tests/Check.csproj with .NET 8. These check source wiring, C# syntax and standalone gameplay logic. Unity import, API compilation, Android packaging, actual image quality, frame rate and touch response still require verification.
