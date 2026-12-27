#!/usr/bin/env python3
"""Transliterate selected titles to stable ASCII slugs, preserving old URLs."""
import ctypes
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CF = ctypes.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
CF.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
CF.CFStringCreateWithCString.restype = ctypes.c_void_p
CF.CFStringCreateMutableCopy.argtypes = [ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p]
CF.CFStringCreateMutableCopy.restype = ctypes.c_void_p
CF.CFStringTransform.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_bool]
CF.CFStringTransform.restype = ctypes.c_bool
CF.CFStringGetCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32]
CF.CFStringGetCString.restype = ctypes.c_bool
CF.CFRelease.argtypes = [ctypes.c_void_p]

def transliterate(value):
    encoding = 0x08000100
    source = CF.CFStringCreateWithCString(None, value.encode(), encoding)
    target = CF.CFStringCreateMutableCopy(None, 0, source)
    transform = CF.CFStringCreateWithCString(None, b'Any-Latin; Latin-ASCII', encoding)
    try:
        if not CF.CFStringTransform(target, None, transform, False):
            raise ValueError('Could not transliterate title')
        buffer = ctypes.create_string_buffer(8192)
        if not CF.CFStringGetCString(target, buffer, len(buffer), encoding):
            raise ValueError('Transliterated title too long')
        return buffer.value.decode('utf-8')
    finally:
        CF.CFRelease(transform)
        CF.CFRelease(target)
        CF.CFRelease(source)

def main():
    ids = set(map(int, sys.argv[1:]))
    path = ROOT / 'data/library/resources.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    found = set()
    for item in data['resources']:
        rid = int(item['id'])
        if rid not in ids:
            continue
        found.add(rid)
        name = re.sub(r'[^a-z0-9]+', '-', transliterate(item['title']).lower()).strip('-')[:80].rstrip('-')
        if not name:
            raise ValueError(f'No usable title for {rid}')
        slug = f'{name}-{rid}'
        old = item['detailSlug']
        if old != slug:
            item['previousSlugs'] = list(dict.fromkeys(item.get('previousSlugs', []) + [old]))
            item['detailSlug'] = slug
            print(f'{rid}: {old} -> {slug}')
    if found != ids:
        raise ValueError(f'Unknown IDs: {ids - found}')
    slugs = [item.get('detailSlug') for item in data['resources']]
    if len(slugs) != len(set(slugs)):
        raise ValueError('Duplicate slug')
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')

if __name__ == '__main__':
    main()
