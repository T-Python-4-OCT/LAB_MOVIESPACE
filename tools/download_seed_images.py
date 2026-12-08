"""Optional: restore bundled static seed images from their documented sources.
Run from any directory: .venv/Scripts/python.exe tools/download_seed_images.py
This does not change the database or uploaded media. Network access is needed.
"""
from pathlib import Path
from io import BytesIO
import hashlib
import json
import requests
from PIL import Image, ImageOps

root = Path(__file__).resolve().parent.parent
manifest_path = root / 'static/images/manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
for entry in manifest:
    path = (root / entry['path']).resolve()
    if not path.is_relative_to((root / 'static/images').resolve()):
        raise ValueError('Manifest path must stay inside static/images')
    response = requests.get(entry['download_url'], headers={'User-Agent': 'Mozilla/5.0 (MovieSpace educational lab)'}, timeout=60)
    response.raise_for_status()
    image = ImageOps.exif_transpose(Image.open(BytesIO(response.content))).convert('RGB')
    dimensions = image.size
    image.thumbnail(tuple(entry['dimensions']), Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, 'WEBP', quality=86, method=6)
    entry.update(resolved_url=response.url, source_dimensions=dimensions, dimensions=image.size, bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(entry['path'])
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
