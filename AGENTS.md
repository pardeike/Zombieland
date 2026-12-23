This is a project for a Mod for the game RimWorld. Last time it was worked on and was fully functional was with RimWorld 1.4. Since then, RimWorld was updated twice with major refactoring of the game code, first to 1.5 and then to 1.6 which makes this mod very incompatible with the latest version of the game.

This mod is not a small simple mod. It is almost a game in itself. It uses a lot of complex mechanics and has lots of diverging concepts that are different or change the typical game functions. As such, several programmers have tried to upgrade and refactor it and have not succeeded or only made partial changes.

Because of this, it is mandantory to work in clear defined units, keep changes minimal and efficient. At first, the mod will not start at all. It will have many many problems and it won't compile at first but even after making it compile it will most likely start with many errors. Once those are addressed, the next expected thing will be that even without errors, the functionality will most like not work, not show, do something differently. This is the hard part because RimWorld is a complex game with many different situations, environments, pawns and interactions and Zombieland introduces so many features and functions that it will be hard to test each and every of them with all these aspects. That requires a lot of testing and maybe a full test strategy.

Your job as an agent is to keep track of this situation, not get lost or off track, find the specific fixes that make Zombieland work again, test it with as many different scenarios as possible.

While I am confident in your capabilities, it is very important that you find effective ways to work. That includes working evidence based - may it be on the source code level where you use the MCP decompiler to learn about RimWorld 1.4 and 1.6 code, or use the MCP GABS server to control RimWorld during test cycles. Even the test automation will take too much tokens, context or time if not automated in itself so you need to create a collection of saved game states and saved lua scripts that run specific sequences like load, set up, test in one go to save time.

You will also need to not get down the rabbit hole of quick decisions on how to adapt to the structural changes that 1.4->1.6 brings with it. Pawns and aspects of them are rendered completely different. Zombieland does a lot of Harmony patches and its not just about making them compile again but also finding out if some of them are still 'the right way to do it' and maybe need to be redesigned. There are new pawn types and behavious that need not only a refactoring but decisions on how the Zombieland logic should behave on these new things.

So go ahead and create a work cycle that keeps track of the overall progress, the problems, the decisions and the pitfalls and make sure it just does not grow endlessly. I think you should build up some meta rules similar to i.e. "we need to clean out outdated and useless information/guidelines from our collection of documents regularily". Or that it is maybe wise to keep a collection of architectural decissions that we also revisit sometimes. And how to improve the code, test, fix cycle. Or how to track token consumption to avoid spending all the weekly allowance in the first two days by working efficient, removing token exploding files/structures and minimizing context polution (no compiler output, just ok or error for example).

Project workflow:

- Run `env -u RIMWORLD_MOD_DIR ./scripts/build-quiet.sh` for the local Release build and all checks. It never deploys. It also formats the code.
- Set `RIMWORLD_MOD_DIR` to the RimWorld 1.7 `Mods` directory to also deploy and create the ZIP. A running game stops the deployment.
- The command prints `ok`, or the failed step and the log path.
- `.steam-mods.json` repeats the mod version, the package versions and the image sizes for `modctl validate` in steam-mods. Update it when they change.
- Add `--legacy-root=PATH` with the published 1.4 and 1.6 payload to a local build to write and verify `artifacts/ZombieLand.zip` and to test the installer. A deployment always needs it.
- For macOS 1.7, use the outer `<RimWorld install>/Mods`, not `RimWorldMac.app/Mods`. The guard refuses the wrong path.
- Keep `scripts/rimworld_deploy_guard.py` as rendered from the steam-mods template. `scripts/install-package.py` owns the installation rules.
- The workflow never starts or stops RimWorld. Use GABS for that.
- A deploy mirrors the packaged `1.7/`, replaces the repository-owned root and About files, then verifies the installed payload and the ZIP.
- `Directory.Build.props` owns the mod version. Every build syncs `About/About.xml` and `About/Manifest.xml` from it.

Rules:

- Do not spend agent time hand-formatting code. `scripts/build-quiet.sh` automatically formats all C# from `.editorconfig` and changed active XML-like files before compiling; use `scripts/format-project.sh --check` for a read-only check. Keep `1.4/`, `1.6/`, and `Originals/` out of this automated formatting.
- automate repeated tasks with scripts (either bash or lua inside GABS)
- working small iterations is good but has the problem that the overall ceremony is slow and uses a lot of tokens. find a balance
- find a way to analyse the rimworld log in a token efficient way (with a script that de-dups errors/stacktraces)
- I will run in in high-thinking and non-fast mode to prevent hitting the token limit. if you have a particular har problem, find a way to run a sub-agent with xhigh-thinking on a limited problem/time.
- use brrainztools efficiently and use it only if you really need to (saves tokens)
- you have a tendency to double check or multi-compile things. find a way to have a clear work cycle that is not wasteful
- keep track of what you are doing but make sure you do not simply pile up work log after work log
- make sure you read the *important* work documents regularily - they have no purpose if you only creete but never read them
- use `docs/README.md` as the documentation map; update an existing owner instead of creating another session-specific Markdown file
- read `scripts/README.md` before changing or running project automation; it is the documentation owner for supported validation, diagnostics, asset-bundle, soundtrack, and benchmark workflows

Review and fix triage:

- Follow the global engineering and review philosophy. A review severity label or a violated design sentence does not by itself require code; verify the scenario and classify it as fix, simplify, accept, or defer.
- For Zombieland, new placement, lifecycle, serialization, or Harmony machinery is justified when it prevents a reachable player-visible failure such as permanent state corruption, save breakage, a blocked progression or interaction, scarce-resource loss, a broken advertised value, or failure in a supported mod configuration. Rare self-correcting timing, cosmetic handoff, or deliberate order-cancellation edges normally are not.
- The feature specification is a design owner, not an immutable external standard. If a low-value promise requires disproportionate state or special cases, prefer simplifying the promise and updating the owner coherently.
- Before implementing a review suggestion, check whether deleting the special case, using an existing general mechanism, or accepting the behavior is safer. Assess the whole player flow and adjacent effects rather than fixing only the reported line.
- Keep proof proportional. Extend an existing broad contract when the scenario matters; do not add a large BridgeTools probe for a tiny local fix or an accepted compromise.
- After a cluster of review-driven commits, audit its net production, runtime, persistence, documentation, and test complexity. Remove machinery whose maintenance cost now exceeds the behavior it protects, and stop recursive review rounds when the remaining findings fail the practical-impact threshold.

Commit policy:

- Before committing, add every player-visible or player-relevant change to `PENDING_RELEASE_NOTES.md` as a short, simple item; never add implementation, test, audit, or other internal-only work.
- When preparing a release, use the items in `PENDING_RELEASE_NOTES.md` as the release note source.
- Before committing the release version bump, preserve the current release-note contents, then clear `PENDING_RELEASE_NOTES.md`; commit the empty file with the bumped metadata and rebuilt DLLs so released items never carry into the next release.
- The 1.4 and 1.6 DLLs and resources are frozen. Do not rebuild, restore, or replace them during 1.7 work.
- Normal source commits omit incidental rebuilt `1.7/Assemblies/ZombieLand.dll` changes unless preparing a release or updating a consumed dependency.
- The final tested 1.7 release commit includes the rebuilt `1.7/Assemblies/ZombieLand.dll` together with the version files changed by the bump, currently `Directory.Build.props`, `About/About.xml`, and `About/Manifest.xml`. A non-release dependency-coherence commit also includes the complete affected dependent DLL set from one validated build. A version bump or `Configuration=Release` build alone is not either boundary.
- Do not use `.gitignore` or `git update-index --skip-worktree` as the shared policy for these DLLs. They are tracked files and release commits must remain able to update them intentionally.

DLL and BridgeTools deployment invariant:

- The only valid local deploy shape for this repo is a paired deploy rooted at the active RimWorld `Mods` folder: `$(RIMWORLD_MOD_DIR)/ZombieLand/1.7/Assemblies/ZombieLand.dll` and `$(RIMWORLD_MOD_DIR)/../BridgeTools/Zombieland/Zombieland.BridgeTools.dll`.
- `RIMWORLD_MOD_DIR` must point at the RimWorld `Mods` folder whose sibling `../BridgeTools` directory is the global BridgeTools directory RimBridge will load for that same game install. Do not deploy the mod DLL to one Mods folder and the companion DLL to an unrelated BridgeTools folder.
- The `Source/ZombieLand.csproj` `CopyToRimworld` target deliberately derives the companion destination from `$(RIMWORLD_MOD_DIR)\..\BridgeTools`; do not replace this with a separate override unless the deployment model itself changes and this invariant is updated first.
- If the wrong BridgeTools copy was touched during diagnosis, treat that as a stale side effect, not as an alternate supported deploy path. Rebuild with the correct `RIMWORLD_MOD_DIR` so the mod DLL and companion DLL are in sync.
- Deployment must reject incomplete or symlinked 1.4/1.6 payloads before writes. Never rewrite or delete installed frozen 1.4/1.6 files, even when their bytes differ from the published baseline. Deployment replaces the repository-owned files (`1.7/`, `About/`, `LoadFolders.xml`, `README.md`, `LICENSE`) and verifies them against the package stage. Public ZIPs still use the pinned published baseline.

Asset bundle workflow:

- Active native shader source belongs in `1.7/Shaders`, with ShaderDefs in `1.7/Defs/ShaderDefs`. Use the normal mod build to package and deploy it.
- Use `-WatchShaders` only for isolated development sessions. Finish shader changes with the normal paired build, deployment, and fresh runtime validation.
- The Unity project still supplies the dust prefab and textures. The main-menu colour effect also retains its bundled shader until native GUI rendering supports its blend states. Do not delete this project.
- Use `./scripts/build-assetbundles.sh` for Unity shader and asset bundle builds from `Originals/Effects`; do not re-invent manual Unity command lines or rely on the GUI for routine bundle work.
- For quick local shader/material iteration, use `./scripts/build-assetbundles.sh --current` or `--quick`; on this Mac it rebuilds only `1.7/Resources/MacOS/zombieland`.
- For release-like validation, use `./scripts/build-assetbundles.sh --full`; it rebuilds and validates `1.7/Resources/Win64/zombieland`, `1.7/Resources/Linux/zombieland`, and `1.7/Resources/MacOS/zombieland`.
- The bundle output path is always `1.7/Resources/{OS}/zombieland`. If Unity generates files under `Originals/Effects/Assets/AssetBundles` or `Originals/Effects/Assets/_Zombieland`, treat them as intermediates; the mod consumes the copied files under `1.7/Resources`.
- Read `scripts/README.md` before changing the Unity asset bundle workflow. It documents the script parameters, Unity methods, Rosetta requirement on Apple Silicon, validation output, and generated cache cleanup expectations.

Runtime folder policy:

- Root runtime folders are forbidden: do not add or edit root `Assemblies`, `Defs`, `Languages`, `Libraries`, `Patches`, `Resources`, `Shaders`, `Sounds`, or `Textures`.
- RimWorld 1.4 payload is frozen under `1.4/`; do not change it unless intentionally repairing or releasing the preserved 1.4 payload.
- RimWorld 1.6 payload is frozen under `1.6/`. Never modify its DLLs or resources during 1.7 work.
- RimWorld 1.7 content work belongs under `1.7/`. Current `Source/` projects build only 1.7, using .NET 10 and AnyCPU.
- Packaging and deployment require an explicit installed/released legacy root. Its 1.4/1.6 files must match `scripts/published-baseline.json`. Preserve them and the load-folder lookup order.
- Repository 1.6 resources differ from Steam in 30 files. Never substitute them silently or overwrite either baseline.
- Read `scripts/README.md` for the 1.7 SDK and dependency prerequisites.
- The companion restores published RimBridgeServer.Sdk 2.0.0 from NuGet.org. No local SDK package or feed is required. Never ship the SDK DLL.

Operating model:

- Static/decompiler pass first. For every Harmony patch group, prove the target exists, the signature still matches, closure/delegate targets still have the same role, and the patch still makes semantic sense in RimWorld 1.7 before launching the game. This catches stale targets and 1.4-era assumptions early.
- Generic bridge primitives second. Prefer broad reusable tools such as spawn thing, spawn pawn, set contamination, select, hover, run ticks, save, load, list logs, screenshot, and read semantic state. These are the stable automation surface.
- Custom bridge contracts only when they become reusable evidence. A contract is justified when it covers a named matrix row or scenario cluster. A one-off tool that only proves one hunch should usually be deleted, folded into a generic helper, or promoted into a broader scenario contract afterward.
- Scenario fixtures over microscopic contract sprawl. Use isolated contracts to find and fix narrow behavior, then escalate to combined save-load fixtures that prove the behaviors coexist in one map/session.
- Treat logs and screenshots as first-class evidence. For UI, rendering, quests, and native crashes, no warning-or-higher logs after build/save/load/runtime steps is a useful regression signal, not fluff.
- Use hard session boundaries. A good session ends with build status, tests run, save names touched, files changed, temporary diagnostics removed or explicitly marked, docs updated, and next blocker or next slice.
- Do not add artificial pauses to stretch token usage unless the user explicitly asks again.
- Use `coverage/ZL_COVERAGE_INDEX.tsv` as a planning index when starting a new coverage slice or when the next target is unclear. It is advisory, not authoritative: verify rows against local source, `TEST_COVERAGE.md`, `TEST_SCENARIOS.md`, `TEST_PATCH_AUDIT.md`, local inventory scripts, decompiler evidence, logs, and live RimBridge results before claiming coverage. Do not pivot away from an active named scenario solely because the index suggests another high-priority row; finish or explicitly park the active scenario first.
- Final DLC stretch, started 2026-06-01: the active runtime scope is Core plus all official DLCs, Zombieland, and RimBridgeServer; Harmony is expected as the required patching dependency. Official DLCs add XML/content and activate existing RimWorld 1.7 code paths; they do not change the game assembly, so this is not a full retest trigger. Do not spend this pass retesting optional-mod compatibility, broad Core baseline behavior, or every previously covered scenario unless source changes, the current DLC-only loadout exposes a regression, or the user names a player-facing scenario. Start from static/decompiler checks, then use generic bridge primitives to spawn or exercise DLC content only where official DLC defs/content can reach a previously unavailable branch, such as Biotech pollution/mech/gene/child thought behavior and Odyssey sand/environment behavior. Be strict about this: spawning arbitrary DLC items is not useful by itself; it is only evidence when the spawned DLC content activates a named branch, def gate, pawn type, job, thought, terrain, product, or semantic surface that Core-only testing could not reach.

Anything else should be solved in the same spirit as what I just wrote above.
