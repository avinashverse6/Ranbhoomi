# Development

Use official Godot 4.8 stable and matching Android templates. The Compatibility renderer uses OpenGL ES 3. The Android SDK configuration is in [Godot source](https://github.com/godotengine/godot/blob/4.8-stable/platform/android/java/app/config.gradle).

On Linux put godot on PATH, set JAVA_HOME to JDK 17 and ANDROID_HOME to the SDK with cmdline-tools/latest, platform-tools, platforms/android-36 and build-tools/36.1.0. Install the templates via Godot. Run these from the repository root.

    godot --headless --import
    godot --headless --quit-after 12
    godot --headless --script tests/smoke.gd
    bash scripts/android.sh

The script uses temporary editor settings and a disposable signing key. Presets alone export unsigned packages. Never commit keys. Check build/SHA256SUMS with sha256sum -c build/SHA256SUMS.

For device QA install the matching test APK, enable airplane mode, launch from the home screen, move while rotating, push into each wall, resume after backgrounding and verify both controls reset. Record device, ABI, Android version, build SHA and any rendering glitches.

The five bots use a one-metre AStarGrid2D map of static barricades, village cover, the gate and corner towers. Village props in game/fort_art.gd register collision and blocked grid cells together. The ring holds for 12 seconds and then contracts over 78 seconds. Smoke tests use a dedicated user://test-matches.cfg. Normal matches use user://matches.cfg.

Each CI APK archive contains a matching checksum. Run sha256sum -c armv7.apk.sha256 inside the extracted ARMv7 archive. For rendered desktop QA run mkdir -p build then xvfb-run -a godot --audio-driver Dummy --script tests/render.gd. Verify build/menu.png and build/court.png visually. Run godot --headless --fixed-fps 60 --script tests/match.gd for an accelerated passive-player regression.

tests/armory.gd checks bow line of sight, cover, gear, jump and crouch. tests/match.gd runs one passive match at each difficulty. tests/render.gd enters play from the menu, stages village positioning and an eight-item inventory for screenshot coverage, and saves menu.png, court.png and pack.png. Use the CI runner or an X server. Synthetic sound playback requires a real output driver.

## M02s test candidate

Render with the CI virtual display settings (1920 by 1080). The test first uses the project entry point, then stages the archery, pack and portrait views. Four fixed-camera views measure the presets and check button bounds at 854 by 480, 960 by 540, 1280 by 720 and 1600 by 720. Render timings include frame caps.

On the M02s, extract the ARMv7 archive and verify its SHA-256. Check that prior data can be lost before uninstalling any older test build. Start offline on Low, then try Ultra Low. Compare three ten-minute sessions, checking thermal throttling, memory pressure, sound, UI legibility, touch aiming while moving, arrow dodges at cover, and interrupted matches. Record build ID and Android ABI. Do not use a test key for release.
