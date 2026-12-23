#!/usr/bin/env python3
"""Check the published 1.4/1.6 payload and the ZIP against published-baseline.json."""

from pathlib import Path
import hashlib
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile


root = Path(__file__).resolve().parent.parent


def excluded(path):
    return (path.name in {'.DS_Store', '0Harmony.dll'} or path.name.startswith('._')
            or path.suffix in {'.pdb', '.mdb'} or path.name.endswith('.deps.json')
            or 'BridgeTools' in path.parts or path.name.startswith('RimBridgeServer'))


def verify_baseline(mods):
    value = os.environ.get('ZOMBIELAND_LEGACY_MOD_ROOT')
    if not value:
        raise SystemExit('Select --legacy-root=PATH. Repository and Steam 1.6 resources differ.')
    legacy = Path(value).resolve()
    if legacy == root or legacy.is_relative_to(root / 'artifacts'):
        raise SystemExit('Use the preserved installed/released baseline, not the working checkout or artifacts.')
    if mods:
        target = (Path(mods) / 'ZombieLand').resolve()
        if legacy == target or legacy.is_relative_to(target):
            raise SystemExit('The legacy baseline cannot be inside the deployment destination.')
    if ET.parse(legacy / 'About/About.xml').findtext('packageId') != 'brrainz.zombieland':
        raise SystemExit('The selected legacy baseline is not Zombieland.')
    old_load = ET.parse(legacy / 'LoadFolders.xml')
    new_load = ET.parse(root / 'LoadFolders.xml')
    pin = json.loads((root / 'scripts/published-baseline.json').read_text())
    actual = {}
    for version in ('1.4', '1.6'):
        if [x.text for x in old_load.findall(f'v{version}/li')] != [x.text for x in new_load.findall(f'v{version}/li')]:
            raise SystemExit(f'Legacy load folders differ for {version}. Preserve their lookup order before packaging.')
        for path in (legacy / version).rglob('*'):
            if path.is_file() and path.name != '.DS_Store' and not path.name.startswith('._') and path.suffix not in {'.pdb', '.mdb'}:
                actual[path.relative_to(legacy).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != pin['files']:
        changed = sorted(name for name in pin['files'].keys() | actual.keys() if pin['files'].get(name) != actual.get(name))
        raise SystemExit(f'{legacy} does not match scripts/published-baseline.json ({pin["source"]}): {", ".join(changed[:8])}')


def verify_package():
    pin = json.loads((root / 'scripts/published-baseline.json').read_text())['files']

    # Frozen 1.4/1.6 come from the pinned published baseline. Everything else comes from the checkout.
    expected = set(pin)
    for folder in ('1.7', 'About'):
        expected.update(path.relative_to(root).as_posix() for path in (root / folder).rglob('*')
                        if path.is_file() and not excluded(path))
    expected.update(('LoadFolders.xml', 'LICENSE', 'README.md'))
    with zipfile.ZipFile(root / 'artifacts/ZombieLand.zip') as package:
        names = {entry.filename for entry in package.infolist() if not entry.is_dir()}
        if names != expected:
            raise SystemExit(f'Package file set differs: missing={sorted(expected - names)}, extra={sorted(names - expected)}')
        for required in ('About/About.xml', 'LoadFolders.xml', '1.4/Assemblies/ZombieLand.dll',
                         '1.6/Assemblies/ZombieLand.dll', '1.7/Assemblies/ZombieLand.dll',
                         '1.7/Assemblies/CrossPromotion.dll', '1.7/Assemblies/Newtonsoft.Json.dll'):
            if required not in names:
                raise SystemExit(f'Package is missing {required}')
        for name in names:
            if excluded(Path(name)):
                raise SystemExit(f'Package contains a development file: {name}')
            data = package.read(name)
            if name in pin:
                if hashlib.sha256(data).hexdigest() != pin[name]:
                    raise SystemExit(f'Package differs from scripts/published-baseline.json: {name}')
            elif data != (root / name).read_bytes():
                raise SystemExit(f'Package differs from current source: {name}')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'baseline':
        verify_baseline(sys.argv[2])
    elif sys.argv[1:] == ['package']:
        verify_package()
    else:
        raise SystemExit('Usage: verify-package.py baseline MODS_OR_EMPTY | package')
