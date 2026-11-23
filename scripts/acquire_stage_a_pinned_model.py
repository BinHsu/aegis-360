#!/usr/bin/env python3
"""Bounded explicit public-data acquisition; never loads or executes model files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time
import urllib.parse
import urllib.request

CHUNK = 1024 * 1024
DATA = Path('/Volumes/T7/aegis-360-items')


def allowed_url(url):
    value = urllib.parse.urlsplit(url)
    host = value.hostname or ''
    return (value.scheme == 'https' and value.username is None and value.password is None
            and value.port in (None, 443) and
            (host == 'huggingface.co' or host in ('us.aws.cdn.hf.co', 'us.gcp.cdn.hf.co',
             'cdn-lfs-us-1.hf.co', 'cdn-lfs-eu-1.hf.co') or host.endswith('.xethub.hf.co')))


class PinnedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed_url(newurl):
            raise ValueError('redirect outside approved public HTTPS hosts')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def validate_manifest(value):
    if value.get('schema_version') != 'aegis360.pinned-public-model-acquisition.v1':
        raise ValueError('manifest schema')
    revision = value['source_revision']; repository = value['source_repository']
    if not re.fullmatch('[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+', repository) or not re.fullmatch('[0-9a-f]{40}', revision):
        raise ValueError('unpinned source')
    if value['source_base_url'] != f'https://huggingface.co/{repository}/resolve/{revision}/':
        raise ValueError('source mismatch')
    root = Path(value['destination_root'])
    if root.parent != DATA/'models' or not re.fullmatch('[a-z0-9-]+', root.name):
        raise ValueError('destination outside model space')
    files = value['files']; names = [f['name'] for f in files]
    if not files or len(names) != len(set(names)):
        raise ValueError('empty or duplicate files')
    for f in files:
        name = f['name']
        if (name != Path(name).name or name in ('.', '..') or '/' in name or '\\' in name
                or not (name == '.gitattributes' or name.endswith(('.json','.jinja','.txt','.md','.safetensors')))
                or type(f['bytes']) is not int or f['bytes'] <= 0
                or not re.fullmatch('[0-9a-f]{40}', f['git_blob_sha1'])
                or ('sha256' in f and not re.fullmatch('[0-9a-f]{64}', f['sha256']))):
            raise ValueError('invalid file declaration')
        if name.endswith('.safetensors') and 'sha256' not in f:
            raise ValueError('weights lack upstream SHA-256')
    total = sum(f['bytes'] for f in files)
    if (total != value['expected_total_bytes'] or not 0 < total <= value['max_total_download_bytes'] <= 8*1024**3
            or not 0 < value['max_elapsed_seconds'] <= 1800):
        raise ValueError('invalid transfer bounds')
    return root


def verify_digest(item, size, sha256, blob_sha1):
    if size != item['bytes'] or (sha256 != item['sha256'] if 'sha256' in item else blob_sha1 != item['git_blob_sha1']):
        raise ValueError('upstream byte size or content ID mismatch')


def acquire(manifest, opener=None):
    root = validate_manifest(manifest)
    if root.exists():
        raise ValueError('destination exists; inspect instead of automatic retry')
    if DATA.resolve() != DATA or root.parent.resolve() != DATA/'models':
        raise ValueError('unexpected data-root indirection')
    if shutil.disk_usage(root.parent).free < manifest['max_total_download_bytes']+1024**3:
        raise ValueError('insufficient external free space')
    root.mkdir(mode=0o700)
    opener = opener or urllib.request.build_opener(PinnedRedirect())
    started = time.monotonic(); deadline = started+manifest['max_elapsed_seconds']
    state = dict(state='running',files=[],completed_bytes=0,current_file=None,current_bytes=0)

    def persist():
        state['elapsed_seconds'] = round(time.monotonic()-started,3)
        temporary = root/'acquisition-status.next'
        temporary.write_text(json.dumps(state,sort_keys=True,indent=2)+'\n')
        os.replace(temporary,root/'acquisition-status.json')

    persist()
    try:
        for item in manifest['files']:
            if time.monotonic() >= deadline: raise TimeoutError('total deadline')
            name=item['name'];state.update(current_file=name,current_bytes=0);persist()
            url=manifest['source_base_url']+urllib.parse.quote(name)
            if not allowed_url(url): raise ValueError('source host')
            request=urllib.request.Request(url,headers={'User-Agent':'aegis360-pinned-data/1'})
            digest=hashlib.sha256();blob=hashlib.sha1(b'blob '+str(item['bytes']).encode()+b'\0');size=0
            partial=root/(name+'.partial');report=64*CHUNK
            with opener.open(request,timeout=min(45,max(1,deadline-time.monotonic()))) as response:
                if not allowed_url(response.url): raise ValueError('response host')
                with partial.open('xb') as out:
                    while True:
                        if time.monotonic() >= deadline: raise TimeoutError('total deadline')
                        chunk=response.read(min(CHUNK,item['bytes']-size+1))
                        if not chunk: break
                        size+=len(chunk)
                        if size>item['bytes'] or state['completed_bytes']+size>manifest['max_total_download_bytes']:
                            raise ValueError('transfer byte cap exceeded')
                        out.write(chunk);digest.update(chunk);blob.update(chunk)
                        if size>=report:
                            state['current_bytes']=size;persist();report+=64*CHUNK
                    out.flush();os.fsync(out.fileno())
            verify_digest(item,size,digest.hexdigest(),blob.hexdigest())
            os.link(partial,root/name);partial.unlink()
            state['files'].append(dict(name=name,bytes=size,sha256=digest.hexdigest(),computed_content_git_blob_sha1=blob.hexdigest()))
            state['completed_bytes']+=size;state['current_bytes']=0;persist()
        state.update(state='acquired_verified_bytes',current_file=None);persist()
    except Exception as error:
        state.update(state='failed',error_type=type(error).__name__)
        # Do not log signed redirect URLs or response secrets.
        persist();raise
    return state


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--manifest',type=Path,required=True);parser.add_argument('--sha256',required=True)
    args=parser.parse_args();raw=args.manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=args.sha256:raise SystemExit('manifest hash changed')
    try:
        result=acquire(json.loads(raw))
    except Exception as error:
        raise SystemExit('acquisition failed: '+type(error).__name__+'; retained status and partial files') from None
    print(json.dumps({'state':result['state'],'files':len(result['files']),'bytes':result['completed_bytes']}))

if __name__=='__main__':main()
