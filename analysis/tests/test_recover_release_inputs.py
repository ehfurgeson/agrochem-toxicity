import csv
import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bundle_access import Resolver, inspect_bundle
from recover_release_inputs import run


def test_recovery_checks_immutable_blob_before_writing_and_maps_exact_path(tmp_path):
    repo = tmp_path / 'repo'
    repo.mkdir()
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    native = repo / 'native.csv'
    native.write_bytes(b'cell,value\n1,60\n')
    subprocess.run(['git', '-C', str(repo), 'add', 'native.csv'], check=True)
    subprocess.run(['git', '-C', str(repo), '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                    '-c', 'core.hooksPath=/dev/null', 'commit', '-qm', 'fixture', '--no-gpg-sign'], check=True)
    commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
    index = tmp_path / 'recovery.csv'
    def write(digest):
        with index.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=['recorded_path', 'git_commit', 'git_path', 'expected_sha256'])
            writer.writeheader()
            writer.writerow({'recorded_path': 'old/cells.csv', 'git_commit': commit,
                             'git_path': 'native.csv', 'expected_sha256': digest})
    output = tmp_path / 'recovered'
    write('0' * 64)
    with pytest.raises(ValueError, match='does not match'):
        run(index, repo, output)
    assert not output.exists()
    write(hashlib.sha256(native.read_bytes()).hexdigest())
    run(index, repo, output)
    assert (output / 'old/cells.csv').read_bytes() == native.read_bytes()
    assert all(r['status'] == 'verified' for r in inspect_bundle(output / 'manifest.json', Resolver(tmp_path)))
    with pytest.raises(FileExistsError):
        run(index, repo, output)
