#!/usr/bin/env python3
"""Render static, self-contained documentation SVGs to social-card PNGs.

This script NEVER changes Markdown or source SVGs. It scans existing blog
frontmatter (or accepts a previously generated manifest), checks for dynamic
or external content, renders into a specified staging directory using a local
Chromium binary, and records sizes, hashes, and skipped inputs in JSON.
Existing project PNGs are never overwritten by this script.

Requires Pillow and a local Chromium executable. Use --from-manifest to
re-render the exact source list after articles have switched to PNG. Entries
marked render_method=sharp use a different renderer; verify those with the
render_check command recorded in the manifest instead of comparing Chromium
bytes (font antialiasing can differ).
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import PIL
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / 'memoranexus-docs'
STATIC = DOCS / 'static'
FRONTMATTER_IMAGE = re.compile(r"^image:[ \t]*(?P<quote>[\"']?)(?P<path>/img/[^\s\"']+\.svg)(?P=quote)[ \t]*(?:\#[^\n]*)?$", re.MULTILINE)
BAD_TAGS = {'script', 'foreignobject', 'animate', 'animatemotion', 'animatetransform', 'set', 'video', 'audio'}
DYNAMIC_CSS = re.compile(r'@import|@keyframes|\b(?:animation|transition)\s*:', re.IGNORECASE)
CSS_URL = re.compile(r'url\(\s*([^)]+?)\s*\)', re.IGNORECASE)
LENGTH = re.compile(r'^\s*(\d+(?:\.\d+)?)(px|pt|in|cm|mm)?\s*$')
UNITS = {'': 1, 'px': 1, 'pt': 96 / 72, 'in': 96, 'cm': 96 / 2.54, 'mm': 96 / 25.4}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def discover() -> dict[str, list[str]]:
    found: dict[str, list[str]] = defaultdict(list)
    for article in sorted((DOCS / 'blog').glob('*.md*')):
        text = article.read_text()
        if not text.startswith('---\n'):
            continue
        parts = text.split('---\n', 2)
        if len(parts) != 3:
            continue
        for match in FRONTMATTER_IMAGE.finditer(parts[1]):
            found[match.group('path')].append(str(article.relative_to(ROOT)))
    return dict(found)


def dimensions(svg: ET.Element) -> tuple[int, int]:
    def length(value: str) -> float | None:
        match = LENGTH.fullmatch(value)
        return float(match.group(1)) * UNITS[match.group(2) or ''] if match else None
    w = length(svg.get('width', ''))
    h = length(svg.get('height', ''))
    if w is None and h is None:
        values = re.split(r'[\s,]+', svg.get('viewBox', '').strip())
        if len(values) == 4:
            _, _, w, h = map(float, values)
    if w is None or h is None or w <= 0 or h <= 0:
        raise ValueError('missing or unsupported intrinsic dimensions')
    if not w.is_integer() or not h.is_integer():
        raise ValueError('fractional intrinsic dimensions')
    width, height = int(w), int(h)
    if width > 8192 or height > 8192:
        raise ValueError('intrinsic dimensions exceed renderer limit')
    return width, height


def inspect_svg(path: Path) -> tuple[int, int]:
    raw = path.read_text()
    root = ET.fromstring(raw)
    if root.tag.split('}')[-1].lower() != 'svg':
        raise ValueError('not an SVG root')
    ids = {e.get('id') for e in root.iter() if e.get('id')}
    for element in root.iter():
        tag = element.tag.split('}')[-1].lower()
        if tag in BAD_TAGS:
            raise ValueError(f'dynamic or unsupported element: {tag}')
        values = list(element.attrib.values())
        if tag == 'style' and element.text:
            values.append(element.text)
        for key, value in element.attrib.items():
            name = key.split('}')[-1].lower()
            if name.startswith('on'):
                raise ValueError('event handler')
            if name in {'href', 'src'}:
                if not value.startswith('#'):
                    raise ValueError('external or embedded resource requires separate validation')
                if value[1:] not in ids:
                    raise ValueError(f'unresolved local reference: {value}')
        for value in values:
            if DYNAMIC_CSS.search(value):
                raise ValueError('dynamic CSS')
            for ref in CSS_URL.findall(value):
                ref = ref.strip().strip('"\'')
                if not ref.startswith('#'):
                    raise ValueError('external CSS resource')
                if ref[1:] not in ids:
                    raise ValueError(f'unresolved CSS reference: {ref}')
    return dimensions(root)


def render(chromium: Path, svg: Path, png: Path, width: int, height: int) -> None:
    png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='mn-social-browser-') as profile:
        subprocess.run([
            str(chromium), '--headless', '--no-sandbox', '--disable-gpu',
            '--disable-background-networking', '--disable-sync', '--disable-extensions',
            '--host-resolver-rules=MAP * ~NOTFOUND', '--hide-scrollbars',
            '--force-device-scale-factor=1', '--default-background-color=00000000',
            f'--window-size={width},{height}', f'--user-data-dir={profile}',
            f'--screenshot={png}', svg.as_uri(),
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with Image.open(png) as image:
        if image.format != 'PNG' or image.size != (width, height):
            raise ValueError(f'PNG size mismatch: {image.size}, expected {(width, height)}')
        if image.mode in {'RGBA', 'LA'} and image.getchannel('A').getextrema()[1] == 0:
            raise ValueError('rendered image is fully transparent')
        if max(ImageStat.Stat(image).stddev) < 0.1:
            raise ValueError('rendered image is blank')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True, help='Staging directory outside the project')
    parser.add_argument('--manifest', type=Path, required=True, help='Write a JSON manifest here')
    parser.add_argument('--from-manifest', type=Path, help='Render the source entries from an earlier manifest')
    args = parser.parse_args()
    chromium = args.chromium.resolve()
    if not chromium.is_file():
        parser.error('Chromium executable does not exist')
    output = args.output_dir.resolve()
    if output == ROOT or ROOT in output.parents:
        parser.error('output-dir must be outside the repository')
    output.mkdir(parents=True, exist_ok=True)
    if args.from_manifest:
        previous = json.loads(args.from_manifest.read_text())
        inputs = {entry['image']: entry['articles'] for entry in previous['rendered']}
    else:
        inputs = discover()
    report: dict = {'renderer': {'chromium_version': subprocess.check_output([str(chromium), '--version'], text=True).strip(),
                                'pillow_version': PIL.__version__, 'device_scale_factor': 1,
                                'transparent_background': True}, 'rendered': [], 'skipped': []}
    for image, articles in sorted(inputs.items()):
        try:
            source = (STATIC / image.lstrip('/')).resolve()
            if STATIC.resolve() not in source.parents or not source.is_file():
                raise ValueError('source missing or outside static directory')
            target_rel = image.removeprefix('/img/').removesuffix('.svg') + '.png'
            target = output / target_rel
            project_target = STATIC / 'img' / target_rel
            if project_target.exists() and not args.from_manifest:
                raise ValueError('project PNG already exists; refusing overwrite')
            width, height = inspect_svg(source)
            source_hash = sha256(source)
            render(chromium, source, target, width, height)
            if sha256(source) != source_hash:
                raise ValueError('source changed while rendering')
            entry = {'image': image, 'articles': articles, 'png': '/img/' + target_rel,
                     'width': width, 'height': height, 'source_sha256': source_hash,
                     'png_sha256': sha256(target)}
            report['rendered'].append(entry)
            print(f"Rendered {image}: {width}x{height}", flush=True)
        except (OSError, ValueError, ET.ParseError, subprocess.CalledProcessError) as exc:
            report['skipped'].append({'image': image, 'articles': articles, 'reason': str(exc)})
            print(f"Skipped {image}: {exc}", flush=True)
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(f"Rendered {len(report['rendered'])}; skipped {len(report['skipped'])}")


if __name__ == '__main__':
    main()
