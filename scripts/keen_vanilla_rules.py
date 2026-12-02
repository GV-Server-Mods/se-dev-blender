"""Rebuild references/keen-rules.json: survey the 60 vanilla models with keen_check.py, then build the ranges.

Plain Python; it starts a background Blender (with the SEUT add-on, for its FBX2glTF tool) once per model:

    python keen_vanilla_rules.py --blender <blender.exe> --sdk <ModSDK>\\OriginalContent\\Models\\Cubes --out <folder>
                                 [--rules-out <file>]

The model list and groups come from the current keen-rules.json; MODEL_FILE maps the names that are not the
FBX file's own name. Surveys already in --out are kept, so a rerun after a game update only needs the changed
models' surveys deleted first. About ten minutes for all 60 (Blender 5.3, 2026-12-01). --rules-out defaults to
<out>/keen-rules.json; compare it with the repo's copy before replacing it.
"""
import argparse, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(os.path.dirname(HERE), 'references', 'keen-rules.json')
MODEL_FILE = {
    'L_Battery': 'BatteryLarge', 'L_ConveyorJunction': 'Conveyor', 'L_IonThrusterSmall': 'ThrustSmall',
    'L_ReactorLarge': 'GeneratorLarge', 'S_Battery': 'BatterySmall', 'S_ConveyorJunction': 'Conveyor',
    'S_IonThrusterSmall': 'ThrustSmall', 'S_ReactorSmall': 'GeneratorSmall',
    'N_L_AssemblerIndustrial': 'AdvancedAssemblerIndustrial', 'N_L_HeavyCalibreTurretBody': 'HeavyCalibreTurret_Body',
    'N_L_SurvivalKitReskin': 'SurvivalKit_Reskin', 'N_S_CargoContainerReskinSmall': 'CargoContainerReskin_Small',
    'N_S_MediumCalibreTurretBase': 'MediumCalibreTurret_Base', 'N_S_SurvivalKitReskinSmall': 'SurvivalKit_Reskin_Small',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blender', required=True)
    ap.add_argument('--sdk', required=True, help=r'<ModSDK>\OriginalContent\Models\Cubes')
    ap.add_argument('--out', required=True)
    ap.add_argument('--rules-out')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    groups = json.load(open(RULES, encoding='utf-8'))['groups']
    meta, failed = [], []
    for gk, g in groups.items():
        era, grid = gk.split('-')
        for name in g['models']:
            meta.append({'name': name, 'era': era, 'grid': grid})
            if os.path.exists(os.path.join(a.out, name + '.survey.json')):
                continue
            base = MODEL_FILE.get(name, re.sub(r'^(N_)?[LS]_', '', name))
            folder = os.path.join(a.sdk, grid)
            fbx = next((f for f in os.listdir(folder) if f.lower() == base.lower() + '.fbx'), None)
            if not fbx:
                failed.append(name + ' (no FBX)')
                continue
            t = time.time()
            r = subprocess.run([a.blender, '-b', '-noaudio', '--python-exit-code', '1', '--python',
                                os.path.join(HERE, 'keen_check.py'), '--', '--model', os.path.join(folder, fbx),
                                '--grid', grid, '--era', era, '--name', name, '--out', a.out],
                               capture_output=True, text=True, errors='replace')
            print('%-38s %-36s %s %.0fs' % (name, fbx, 'ok' if r.returncode == 0 else 'FAILED', time.time() - t),
                  flush=True)
            if r.returncode:
                failed.append(name)
                print(r.stdout[-1500:], r.stderr[-1500:])
    meta_path = os.path.join(a.out, 'blocks.json')
    json.dump(meta, open(meta_path, 'w', encoding='utf-8'), indent=1)
    if failed:
        sys.exit('not built, these failed: ' + ', '.join(failed))
    sys.path.insert(0, HERE)
    import keen_check
    keen_check.build_rules(a.out, meta_path, a.rules_out or os.path.join(a.out, 'keen-rules.json'))


if __name__ == '__main__':
    main()
