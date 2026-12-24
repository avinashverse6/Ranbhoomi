# Ranbhoomi · UE 4.27.2 feasibility

**Uncompiled Android experiment. No Unreal APK exists. Do not create a 32 GB Codespace for this build.** Both options shown in Southeast Asia (2 cores / 8 GB RAM and 4 cores / 16 GB RAM) have the same storage blocker. No purchase, account change or provisioned runner is required to read this branch.

The future test is a separate app, `org.avinashverse.ranprobe`. It builds a walled court with two obstacles and a simple pawn at runtime. Drag the left half to move while dragging the right half to orbit. Desktop controls are WASD and left mouse drag. This branch has no engine files, bundled artwork, music, server, prebuild, public port or automated deployment. The C++ references the licensed engine's Entry map and BasicShapes cube by path. No battle royale port is underway. The [Godot candidate](https://github.com/avinashverse6/Ranbhoomi/pull/9) is separate.

## Capacity decision

* Epic's [Linux build guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/linux-quick-start?application_version=4.27) asks for 100 GB free before building. A 128 GB nominal volume would still need measurement after the container, SDK, checkout, dependencies, editor, derived data and cook. Targeting selected Linux tools and Android ETC2 skips some work but still requires a host editor to cook. No measured peak or successful compile here.
* Epic's [4.27 development containers](https://dev.epicgames.com/documentation/en-us/unreal-engine/containers-overview?application_version=4.27) include a slim Linux variant without templates or debug symbols. The runtime image cannot build. Exact 4.27.2 image availability, registry entitlement, unpacked size, Android platform modules, compatible SDK and cook space remain unverified. No evidence this fits 32 GB. Standard [hosted Actions runners](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job) list 14 GB SSD.
* [Personal GitHub Free](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) includes 120 core-hours and 15 GB-month shared across the account. Starting completely unused, 16 cores allow 7.5 running hours, 4 allow 30 and 2 allow 60. No compile time guarantee. At constant 100 GB, 15 GB-month is about 108 hours of storage in a 30-day month. Stopping compute leaves storage accruing. Inspect remaining usage, ensure spending above allowance is blocked, and decline any paid prompt. A stage timeout below cannot stop a Codespace or cap billing. Delete a disposable instance after securely saving original project changes and any private test APK.
* A possible route is an already available, authorized Linux x86-64 workstation with sufficient free storage and RAM. No such host is currently verified. Do not run public PR workflows on a private engine host.

## Safe start on a suitable free host only

1. Check out `feasibility/ue427-armv7`. Use a non-root user. The optional devcontainer only supplies a Linux base. No post-create commands run. Ensure Git, Bash, Python 3, unzip, coreutils, a C++ development environment and the dependencies required by Epic are available. Run from the repository root.

```bash
python3 tools/test.py
bash tools/probe.sh check
```

The tests use synthetic tool output. The preflight creates a private folder under the home directory. To use a different persistent volume set `PROBE_PRIVATE` to a new absolute path **outside** all repositories before running any stage. Stop on failure. Check free space on both listed filesystems and monitor it through every stage.

2. [Codespaces additional repository permissions](https://docs.github.com/en/codespaces/managing-your-codespaces/managing-repository-access-for-your-codespaces) require the same owner. A personal Ranbhoomi Codespace cannot use that mechanism for EpicGames. No access token or private fork is needed for the following route. Sign in to GitHub in your own browser with Epic access. Check [Epic's release announcement](https://forums.unrealengine.com/t/4-27-2-hotfix-released/264618) and the [official tag](https://github.com/EpicGames/UnrealEngine/tree/4.27.2-release). If inaccessible, stop. Download **Code → Download ZIP** at that tag and put it at `$HOME/ran-private/4.27.2-release.zip` on the private host. For a future eligible Codespace, the [official GitHub CLI](https://cli.github.com/manual/gh_codespace_cp) on your own computer can transfer the archive after normal browser authorization.

```bash
gh codespace cp ./UnrealEngine-4.27.2-release.zip remote:ran-private/4.27.2-release.zip -c YOUR_CODESPACE_NAME
```

Never upload the archive to a public repository or issue. No browser session, token, key or private engine logs should be shared. Only use the vendor archive. Version and path checks do not prove provenance. If the ZIP contains unsupported links or is too large, stop. An authorized private checkout of the same tag at `$HOME/ran-private/UE427` can skip the source step. Follow the [Unreal EULA](https://www.unrealengine.com/en-US/eula/unreal). Keep tools and engine source private. Do not redistribute a test package without reviewing the applicable terms.

3. Run `bash tools/probe.sh source` once for ZIP extraction. Inspect the versioned SetupAndroid script. Epic's [requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/android-development-requirements?application_version=4.27) list Android Studio 4.0 and NDK r21d. Its [setup guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-android-sdk-and-ndk-for-unreal?application_version=4.27) lists r21b and command-line tools 8.0. Resolve this against the actual tag. Install the official Linux tools and review applicable licenses yourself. This experiment selects SDK platform 30, build-tools 30.0.3, platform-tools and JDK 8. Set ANDROID_HOME, NDKROOT and JAVA_HOME to their actual absolute paths. These are test choices for sideloading, not a Play Store configuration.

4. Follow Epic's [Linux Android guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/android-on-linux-quick-start?application_version=4.27). Run one stage at a time. Inspect time, free space and quota before each. Setup downloads dependencies and may need system packages. The 30-minute timeout below is an example per invocation. Stop if the pinned version, excluded dependency groups, Linux host, headless cook or SDK proves incompatible. Do not bypass access controls.

```bash
bash tools/probe.sh toolchain
export LIMIT_MINUTES=30
bash tools/probe.sh setup
bash tools/probe.sh compile
bash tools/probe.sh package
```

Packaging requests ARMv7, GLES 3.1, ETC2, development signing and data inside one APK. The verifier checks package, signature validity, minimum and target SDK, launcher, ABI, libUE4 and absence of INTERNET permission. Review all other reported permissions. If an Android plugin reintroduces network permissions the check must fail. No APK is automatically uploaded.

## Physical gate before migration

Copy only the verified test APK privately to the M02s. Check the phone's reported ABI and [GLES 3.1 extensions](https://dev.epicgames.com/documentation/en-us/unreal-engine/android-device-compatibility?application_version=4.27). Install from Files, enable airplane mode and launch from the app icon. Confirm the arena appears, both fingers work together, the camera clears walls, and movement stops on release. Background and reopen the app. Measure launch time, package and installed sizes, frame pacing, memory and heat during sustained play. Around 500 MB is a loose package reference only. RAM and responsiveness need separate measurements. No further migration until these checks pass.

## Alternative hosted capacity check

See the [private Buildkite runbook](docs/BUILDKITE.md) for an optional manual, no-source capacity check. The owner reported a successful capacity check. See [hosted authorization gates](docs/UE-HOSTED.md) before any further action. No engine build has been launched.
