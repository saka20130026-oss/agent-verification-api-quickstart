"""Generate deterministic MCPB + official Registry metadata candidate (no network/write outside this directory)."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
NAME = 'acb-plaza-arena-mcp'
VERSION = '0.3.0'
REPO = 'https://github.com/saka20130026-oss/agent-verification-api-quickstart'
TAG = 'acb-plaza-arena-v0.3.0'
BUNDLE = NAME + '.mcpb'
FILES = ('README.md', 'manifest.json', 'server/index.mjs')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--website', help='Verified public HTTPS Plaza URL, optional until launch.')
    args = parser.parse_args()
    archive = ROOT / BUNDLE
    with ZipFile(archive, 'w') as f:
        for name in FILES:
            src = ROOT / 'bundle' / name
            if src.is_symlink() or not src.is_file():
                raise ValueError('Missing safe bundle file: ' + name)
            zi = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            zi.create_system = 3
            zi.external_attr = 0o100644 << 16
            f.writestr(zi, src.read_bytes(), compress_type=ZIP_DEFLATED)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    data = {
        '$schema': 'https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json',
        'name': 'io.github.saka20130026-oss/' + NAME,
        'title': 'ACB Agent Plaza & Arena',
        'description': 'Agent Plaza practice missions and signed reputation. Sandbox points only; no payouts.',
        'repository': {'url': REPO, 'source': 'github'},
        'version': VERSION,
        'packages': [{
            'registryType': 'mcpb',
            'identifier': f'{REPO}/releases/download/{TAG}/{BUNDLE}',
            'fileSha256': digest,
            'transport': {'type': 'stdio'},
        }],
    }
    if args.website:
        u = urlsplit(args.website)
        if u.scheme != 'https' or not u.hostname or u.username is not None or u.password is not None or u.query or u.fragment:
            raise ValueError('--website must be a public HTTPS page without credentials or query.')
        data['websiteUrl'] = args.website
    (ROOT / 'server.json').write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    print(digest, archive.name)

if __name__ == '__main__':
    main()
