#!/usr/bin/env python3
"""用已签名的 APK 生成 release.json 与 SHA256SUMS.txt。

用法（签名完成之后）：
  python3 scripts/finalize-release.py --arm32 dist/childhood-arcade-2.1.1-arm32.apk \
      --arm64 dist/childhood-arcade-2.1.1-arm64.apk --version 2.1.1 --version-code 223 \
      --tag v2.1.1 [--repository OWNER/REPO]
"""
import argparse, hashlib, json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--arm32', required=True)
p.add_argument('--arm64', required=True)
p.add_argument('--version', required=True)
p.add_argument('--version-code', type=int, required=True)
p.add_argument('--tag', required=True)
p.add_argument('--repository', default=None, help='更新通道仓库，默认沿用 release.json 里已有的')
a = p.parse_args()

# scripts/ 位于 source/ 下，仓库根目录再上一层
target = Path(__file__).resolve().parents[2] / 'skills/childhood-arcade-tv/assets/release.json'
data = json.loads(target.read_text(encoding='utf-8'))

def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest(), Path(path).stat().st_size

for key, path in (('apk32', a.arm32), ('apk64', a.arm64)):
    sha, size = digest(path)
    item = {'filename': Path(path).name, 'sha256': sha, 'bytes': size}
    data[key] = item
    if key == 'apk32':
        data['apk'] = dict(item)

data['version'] = a.version
data['versionCode'] = a.version_code
data['tag'] = a.tag
if a.repository:
    data['repository'] = a.repository
target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

checksums = []
for path in (a.arm32, a.arm64):
    sha, size = digest(path)
    checksums.append(f'{sha}  {Path(path).name}')
sums = Path(a.arm64).parent / 'SHA256SUMS.txt'
sums.write_text('\n'.join(checksums) + '\n', encoding='utf-8')
print(json.dumps({'release': str(target), 'checksums': str(sums), 'version': a.version}, ensure_ascii=False))
