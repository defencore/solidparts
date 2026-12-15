"""Generate one allowlisted SolidParts design in a private working directory."""
import json
import os
import shutil
import sys
from pathlib import Path


def main(item, values, output):
    if item in ('socket-head-cap', 'button-head', 'countersunk', 'hex-head',
                'slotted-cheese-head', 'slotted-pan-head', 'slotted-countersunk', 'flanged-button-head',
                'hex-bolt', 'cross-pan-head', 'cross-countersunk', 'cross-raised-countersunk'):
        from custom_screws import generate
    elif item == 'cross-pin-pinion':
        from pinion import generate
    elif item in ('helical-gear', 'herringbone-gear', 'spur-gear'):
        from custom_wheels import generate
    elif item in ('bevel-gear', 'sector-gear', 'gear-rack', 'internal-gear'):
        from custom_gear_shapes import generate
    elif item == 'planetary-gear-set':
        from custom_planetary import generate
    elif item in ('spur-gear-pair', 'helical-gear-pair', 'herringbone-gear-pair', 'compound-gear-train'):
        from custom_pairs import generate
    elif item in ('flat-belt-drive', 'v-belt-drive', 'timing-belt-drive'):
        from custom_belts import generate
    elif item in ('roller-chain-drive', 'duplex-chain-drive'):
        from custom_chains import generate
    elif item in ('bevel-gear-pair', 'spiral-bevel-gear-pair', 'hypoid-gear-pair',
                  'miter-gear-pair', 'worm-gear-drive', 'internal-gear-pair', 'rack-and-pinion'):
        from custom_remaining import generate
    else:
        raise ValueError('Unknown part.')
    # The imported CAD modules have resolved the CLI. Avoid passing its path back to the launcher.
    os.environ.pop("SOLIDCRAFT_CLI", None)
    return generate(item, values, output)


if __name__ == '__main__':
    # The pip distribution installs a launcher called solidcraft.
    if not os.environ.get('SOLIDCRAFT_CLI') and not shutil.which('solidcraft-cli') and shutil.which('solidcraft'):
        os.environ['SOLIDCRAFT_CLI'] = shutil.which('solidcraft')
    try:
        result = main(sys.argv[1], json.loads(sys.argv[2]), Path(sys.argv[3]))
    except ValueError as error:
        result = {'error': str(error)}
    print(json.dumps(result, allow_nan=False))
