"""Generate a second face width for parallel-axis drives from the base models.

Run from the repository root after the base generators. Requires the project's
installed Node packages to read the same YAML as the catalog builder.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from motion import ROOT, compact_model, run

FAMILIES = ['spur-gear-pair', 'compound-gear-train', 'internal-gear-pair',
            'planetary-gear-set', 'rack-and-pinion']


def widen(folder, source, key, width):
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / f'{folder.name.replace("-", " ").capitalize()} {key}.sc'
        model = Path(tmp) / 'compact.sc'
        run([{'command': 'inspect.interference'}], '--in', source,
            '--param', f'FaceWidth={width:g} mm', '--save', raw)
        compact_model(raw, model)
        report, _ = run([{'command': 'inspect.measure'}, {'command': 'inspect.interference'}],
                        '--in', model)
        assert len(report['bodies']) >= 2 and not report.get('unmeasured_bodies')
        for body in report['bodies']:
            assert body['closed'] and body['volume_mm3'] > 0
            if folder.name == 'rack-and-pinion' and body['name'] == 'Pinion':
                continue  # the hub stands proud of the teeth
            assert abs(body['bbox']['max'][2] - body['bbox']['min'][2] - width) < .001
        assert not any(step.get('error') for step in report.get('timeline', []))
        shutil.copyfile(model, folder/'variants'/(key+'.sc'))
    print('Verified', folder.name, key, flush=True)


def generate(slug):
    folder = ROOT/'gear-drives'/slug
    item = folder/'item.yml'
    header, rows = item.read_text().split('\nvariants:\n')
    records = json.loads(subprocess.check_output(
        ['node', '-e', 'console.log(JSON.stringify(require("yaml").parse(require("fs").readFileSync(0,"utf8"))))'],
        input=rows, text=True))
    output = []
    for index, row in enumerate(records):
        if row['id'].endswith('-wide'):
            continue
        source = folder/('model.sc' if not index else 'variants/'+row['id']+'.sc')
        dims = row['options']
        if 'Face width' in row['specs']:
            dims['Face width'] = row['specs'].pop('Face width')
        output.append(row)
        width = float(dims['Face width'].split()[0]) + 2
        key = row['id'] + '-wide'
        widen(folder, source, key, width)
        output.append({**row, 'id': key, 'options': {**dims, 'Face width': f'{width:g} mm'}})
    lines = [header, 'variants:']
    for row in output:
        lines.append('  - id: ' + row['id'])
        for group in ('options', 'specs', 'seat'):
            lines.append('    ' + group + ':')
            lines.extend(f'      {k}: {json.dumps(str(v), ensure_ascii=False)}' for k, v in row[group].items())
    item.write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--item', choices=FAMILIES)
    args = parser.parse_args()
    for family in [args.item] if args.item else FAMILIES:
        generate(family)
