#!/usr/bin/env python3
"""Verify one real CI run and its downloaded JAR. Outputs stay outside Git."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('run_id', type=int)
parser.add_argument('output_directory', type=Path)
parser.add_argument('--repo', default='ng-trng-phcc/md05_ss07_bai_02')
parser.add_argument('--expected-sha', required=True)
args = parser.parse_args()
out = args.output_directory.resolve()
root = Path(__file__).resolve().parents[1]
assert not out.is_relative_to(root), 'Verification output must be outside source tree'
out.mkdir(parents=True, exist_ok=True)


def gh(*parts):
    return subprocess.check_output(['gh', *parts], text=True)


run = json.loads(gh('run', 'view', str(args.run_id), '--repo', args.repo,
                    '--json', 'databaseId,headSha,status,conclusion,url,jobs'))
assert run['headSha'] == args.expected_sha, 'Wrong commit'
assert (run['status'], run['conclusion']) == ('completed', 'success'), 'Run not successful'
job = next(j for j in run['jobs'] if j['name'] == 'build_job')
assert job['conclusion'] == 'success', 'Job failed'
for name in ['Checkout code', 'Setup Java JDK 17', 'Build Jar',
             'Verify generated JAR', 'Upload Artifact']:
    step = next(s for s in job['steps'] if s['name'] == name)
    assert step['conclusion'] == 'success', (name, step['conclusion'])
logs = gh('run', 'view', str(args.run_id), '--repo', args.repo, '--log')
assert '> Task :bootJar' in logs and 'BUILD SUCCESSFUL' in logs
match = re.search(r'([0-9a-f]{64})\s+build/libs/user-service.jar', logs)
assert match, 'No actual JAR hash in CI log'
remote_hash = match.group(1)
metadata = json.loads(gh('api', f'repos/{args.repo}/actions/runs/{args.run_id}/artifacts'))
assert len(metadata['artifacts']) == 1, 'Unexpected artifact count'
artifact = metadata['artifacts'][0]
assert artifact['name'] == 'user-service-artifact'
assert artifact['workflow_run']['id'] == args.run_id
assert artifact['workflow_run']['head_sha'] == args.expected_sha
assert artifact['size_in_bytes'] > 0 and not artifact['expired']
download = out / 'download'
download.mkdir(exist_ok=True)
assert not list(download.iterdir()), 'Use a fresh verification directory'
subprocess.run(['gh', 'run', 'download', str(args.run_id), '--repo', args.repo,
                '--name', 'user-service-artifact', '--dir', str(download)], check=True)
files = [p for p in download.rglob('*') if p.is_file()]
assert [p.relative_to(download).as_posix() for p in files] == ['user-service.jar']
jar = download / 'user-service.jar'
assert jar.stat().st_size > 0
downloaded_hash = hashlib.sha256(jar.read_bytes()).hexdigest()
assert remote_hash == downloaded_hash, 'CI/download hash mismatch'
with zipfile.ZipFile(jar) as z:
    assert z.testzip() is None, 'Archive CRC error'
    names = z.namelist()
    manifest = z.read('META-INF/MANIFEST.MF').decode()
    assert 'Main-Class: org.springframework.boot.loader.launch.JarLauncher' in manifest
    assert 'Start-Class: com.quickbite.user_service.UserServiceApplication' in manifest
    assert 'Build-Jdk-Spec: 17' in manifest
    assert 'org/springframework/boot/loader/launch/JarLauncher.class' in names
    assert any(n.startswith('BOOT-INF/classes/') for n in names)
    assert any(n.startswith('BOOT-INF/lib/') for n in names)

result = dict(run_id=args.run_id, run_url=run['url'], head_sha=run['headSha'],
              artifact=artifact, jar_path=str(jar), jar_size=jar.stat().st_size,
              remote_jar_sha256=remote_hash, downloaded_jar_sha256=downloaded_hash,
              integrity='MATCH', executable_archive=True, manifest=manifest)
(out / 'run.json').write_text(json.dumps(run, indent=2) + '\n')
(out / 'artifacts.json').write_text(json.dumps(metadata, indent=2) + '\n')
(out / 'ci.log').write_text(logs)
(out / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
(out / 'user-service.jar.sha256').write_text(f'{downloaded_hash}  user-service.jar\n')
print(json.dumps(result, indent=2))
