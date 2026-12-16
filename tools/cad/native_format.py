"""Keep the version of a shipped design only if its complete payload matches."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path


@lru_cache(maxsize=1)
def original_formats():
    return set(json.loads(Path(__file__).with_name('format90.json').read_text()).values())


def original_format(doc):
    if doc['format'] == 'solidcraft/92':
        legacy = dict(doc, format='solidcraft/90')
        raw = json.dumps(legacy, separators=(',', ':'), sort_keys=True).encode()
        if sha256(raw).hexdigest() in original_formats():
            return legacy
    return doc
