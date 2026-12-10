#!/usr/bin/env python3
"""Initialize a private vault and optionally register it with coding agents."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SERVER = HERE / 'personal_vault' / 'server.py'
DEFAULT = Path.home() / 'PersonalVault'

def initialize(root):
    root = root.expanduser().resolve()
    if root == HERE or HERE in root.parents or root in HERE.parents:
        raise ValueError('Choose a vault outside the starter repository and its parent directories.')
    if any((parent / '.git').exists() for parent in (root, *root.parents)):
        raise ValueError('Choose a vault outside existing Git repositories to avoid accidentally publishing notes.')
    if root.exists() and not (root / '.personal-vault').is_file() and any(root.iterdir()):
        raise ValueError('Folder is not empty and is not an existing personal vault; choose another path.')
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(root, 0o700)
    marker = root / '.personal-vault'
    if not marker.exists():
        marker.write_text('Personal Vault v1\n', encoding='utf-8')
        os.chmod(marker, 0o600)
    for folder in ('projects', 'people-and-life', 'interests'):
        (root / folder).mkdir(exist_ok=True, mode=0o700)
    index = root / 'START-HERE.md'
    if not index.exists():
        index.write_text('# My personal vault\n\nThis is my private collection of notes for continuity across AI assistants.\n\nStart with a real topic: save a short summary, then ask another session to find it.\n', encoding='utf-8')
        os.chmod(index, 0o600)
    print('Vault ready:', root)
    return root

def connect(agent, root):
    command = shutil.which(agent)
    if not command:
        print('%s was not found. Install it first or see docs/CONNECT.md.' % agent, file=sys.stderr)
        return False
    check = subprocess.run([command, 'mcp', 'get', 'personal-vault'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if check.returncode == 0:
        print('%s already has a personal-vault entry. Left it unchanged; inspect it before replacing.' % agent)
        return False
    launch = [sys.executable, str(SERVER), '--vault', str(root)]
    args = [command, 'mcp', 'add']
    if agent == 'claude':
        args += ['--scope', 'user', '--transport', 'stdio']
    args += ['personal-vault', '--'] + launch
    result = subprocess.run(args)
    if result.returncode:
        print('Could not register with %s. See docs/CONNECT.md.' % agent, file=sys.stderr)
        return False
    print('Registered with %s. Start a NEW session and ask it to check vault_status.' % agent)
    return True

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', type=Path, default=DEFAULT, help='Private folder, outside this starter repo')
    parser.add_argument('--connect', choices=['codex', 'claude'], action='append', default=[], help='Register with an installed agent (repeatable)')
    opts = parser.parse_args()
    try:
        root = initialize(opts.vault)
        success = all([connect(agent, root) for agent in dict.fromkeys(opts.connect)])
    except (OSError, ValueError) as exc:
        print('Setup stopped:', exc, file=sys.stderr)
        return 1
    print('Next: open a new AI session and follow docs/FIRST-WALKTHROUGH.md.')
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
