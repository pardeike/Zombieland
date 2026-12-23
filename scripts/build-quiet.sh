#!/usr/bin/env bash
# Formats the code, builds the project in Source/ and its BridgeTools companion, and
# checks the versioned XML. The default configuration is Release.
# --legacy-root=PATH or ZOMBIELAND_LEGACY_MOD_ROOT names the published 1.4 and 1.6
# payload. With it, the build also writes and verifies the package and tests the installer.
# With RIMWORLD_MOD_DIR set, the deploy guard installs the mod instead of the test.
# Prints "ok", or the failed step and the log path.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
project="$(ls Source/*.csproj)"
mkdir -p .builds artifacts
log="$root/.builds/build.log"
exec 3>&1
exec >"$log" 2>&1
step="arguments"
child=""
finish() {
	local status=$?
	if ((status == 0)); then
		printf 'ok\n' >&3
	else
		printf 'Failed: %s (exit %s). Log: %s\n' "$step" "$status" "$log" >&3
		tail -25 "$log" >&3
	fi
}
cancel() {
	if [[ -n "$child" ]]; then
		kill -TERM "$child" 2>/dev/null || true
		wait "$child" 2>/dev/null || true
	fi
	exit "$1"
}
run() {
	step="$1"
	shift
	"$@" &
	child=$!
	wait "$child"
	child=""
}
trap finish EXIT
trap 'cancel 130' INT
trap 'cancel 143' TERM

args=()
configuration=(-c Release)
companion="BridgeTools/Zombieland/Zombieland.BridgeTools.dll"
for arg in "$@"; do
	case "$(printf '%s' "$arg" | tr '[:upper:]' '[:lower:]')" in
		*rimworld_mod_dir*)
			printf 'Set RIMWORLD_MOD_DIR in the environment, not as an MSBuild argument.\n'
			exit 2
			;;
		--legacy-root=*)
			export ZOMBIELAND_LEGACY_MOD_ROOT="${arg#*=}"
			continue
			;;
		*buildbridgetools=false*) companion="" ;;
		-c | -c[:=]* | --configuration* | *configuration=*) configuration=() ;;
	esac
	args+=("$arg")
done
mods="${RIMWORLD_MOD_DIR:-}"
legacy="${ZOMBIELAND_LEGACY_MOD_ROOT:-}"
# A deploy always builds the ZIP. Packaging alone needs the explicit target.
[[ -n "$mods" || -z "$legacy" ]] || args+=(-t:PackageMod)
build=(dotnet build "$project" --nologo -v:q -clp:ErrorsOnly ${configuration[@]+"${configuration[@]}"} ${args[@]+"${args[@]}"})

companion_state() {
	stat -f '%i %m %z' "$(dirname "${mods%/}")/$1" 2>/dev/null || printf 'missing\n'
}

if [[ -n "$mods" ]]; then
	run "deployment preflight" python3 scripts/rimworld_deploy_guard.py check-stopped
	companion_before="$(companion_state BridgeTools/Zombieland/Zombieland.BridgeTools.dll)"
fi
if [[ -n "$mods$legacy" ]]; then
	run "legacy baseline" python3 scripts/verify-package.py baseline "$mods"
fi
run "format" scripts/format-project.sh
run "versioned XML" scripts/check-versioned-xml.sh
run "build${legacy:+, package}${mods:+, deploy}" "${build[@]}"
if [[ -n "$mods$legacy" ]]; then
	run "package verification" python3 scripts/verify-package.py package
fi
if [[ -n "$mods" ]]; then
	run "deployed files" cmp 1.7/Assemblies/ZombieLand.dll "$mods/ZombieLand/1.7/Assemblies/ZombieLand.dll"
	run "deployed ZIP" cmp artifacts/ZombieLand.zip "$mods/ZombieLand.zip"
	if [[ -n "$companion" ]]; then
		run "deployed companion" cmp "artifacts/$companion" "$(dirname "${mods%/}")/$companion"
	elif [[ "$(companion_state BridgeTools/Zombieland/Zombieland.BridgeTools.dll)" != "$companion_before" ]]; then
		step="installed companion"
		printf 'A -p:BuildBridgeTools=false deploy changed the installed companion.\n'
		exit 1
	fi
elif [[ -n "$legacy" && -n "$companion" ]]; then
	run "installer test" python3 scripts/test-deploy-preservation.py "$legacy"
fi
