#!/usr/bin/env python3
"""Initialize a private vault and optionally register it with coding agents."""
import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time

from personal_vault.encryption import DEFAULT_IMAGE, DEFAULT_MOUNT, require_open
from personal_vault import semantic, updates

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
    created = root / '.vault-created'
    if not created.exists():
        created.write_text(datetime.date.today().isoformat() + '\n', encoding='utf-8')
        os.chmod(created, 0o600)
    for folder in ('projects', 'people-and-life', 'interests'):
        (root / folder).mkdir(exist_ok=True, mode=0o700)
    index = root / 'START-HERE.md'
    if not index.exists():
        index.write_text('# My personal vault\n\nThis is my private collection of notes for continuity across AI assistants.\n\nStart with a real topic: save a short summary, then ask another session to find it.\n', encoding='utf-8')
        os.chmod(index, 0o600)
    print('Vault ready:', root)
    return root

def connect_antigravity(root, config_path=None, image=None):
    config = config_path or Path.home() / '.gemini' / 'config' / 'mcp_config.json'
    try:
        existing = json.loads(config.read_text(encoding='utf-8')) if config.exists() else {}
        if not isinstance(existing, dict) or not isinstance(existing.get('mcpServers', {}), dict):
            raise ValueError('MCP configuration must be a JSON object with an mcpServers object.')
        servers = existing.setdefault('mcpServers', {})
        if 'personal-vault' in servers:
            print('Antigravity already has a personal-vault entry. Left it unchanged; inspect it before replacing.')
            return False
        launch = [str(SERVER), '--vault', str(root)]
        if image:
            launch += ['--image', str(image)]
        servers['personal-vault'] = {'command': sys.executable, 'args': launch}
        config.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        mode = stat.S_IMODE(config.stat().st_mode) if config.exists() else 0o600
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=config.parent, delete=False) as output:
                temporary = Path(output.name)
                json.dump(existing, output, indent=2, ensure_ascii=False)
                output.write('\n')
            os.chmod(temporary, mode)
            os.replace(temporary, config)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
    except (OSError, ValueError) as error:
        print('Could not update Antigravity configuration; nothing was replaced: %s' % error, file=sys.stderr)
        return False
    print('Registered with Antigravity. Refresh MCP servers or restart, then check vault_status in a NEW session.')
    return True

def connect(agent, root, image=None):
    if agent == 'antigravity':
        return connect_antigravity(root, image=image)
    command = shutil.which(agent)
    if not command:
        print('%s was not found. Install it first or see docs/CONNECT.md.' % agent, file=sys.stderr)
        return False
    check = subprocess.run([command, 'mcp', 'get', 'personal-vault'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if check.returncode == 0:
        print('%s already has a personal-vault entry. Left it unchanged; inspect it before replacing.' % agent)
        return False
    launch = [sys.executable, str(SERVER), '--vault', str(root)]
    if image:
        launch += ['--image', str(image)]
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

def ensure_ollama():
    """Install and start Ollama for full mode, or provide an actionable error."""
    cli = shutil.which('ollama')
    app_cli = Path('/Applications/Ollama.app/Contents/Resources/ollama')
    if not cli and app_cli.is_file():
        cli = str(app_cli)
    if not cli:
        brew = shutil.which('brew')
        if not brew:
            raise ValueError('Full mode needs Ollama. Install it from https://ollama.com/download/mac, open the app, then rerun setup; or choose --mode light.')
        print('Installing Ollama with Homebrew for full semantic search. This downloads software; macOS may ask for approval.', flush=True)
        subprocess.run([brew, 'install', '--cask', 'ollama'], check=True)
        cli = shutil.which('ollama') or (str(app_cli) if app_cli.is_file() else None)
        if not cli:
            raise ValueError('Ollama was installed but its CLI was not found. Open Ollama and rerun setup.')
    try:
        semantic.embed(['search_query: setup check'])
        return
    except semantic.SearchUnavailable:
        pass
    env = os.environ.copy()
    env['OLLAMA_HOST'] = '127.0.0.1:11434'
    if Path('/Applications/Ollama.app').exists():
        subprocess.run(['open', '-a', 'Ollama'], check=False)
    else:
        subprocess.Popen([cli, 'serve'], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for attempt in range(15):
        try:
            subprocess.run([cli, 'list'], env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
            break
        except (subprocess.SubprocessError, OSError):
            if attempt == 14:
                raise ValueError('Start the Ollama app, then rerun setup. For keyword-only setup choose --mode light.')
            time.sleep(1)
    print('Downloading local embedding model %s (about 274 MB).' % semantic.MODEL, flush=True)
    subprocess.run([cli, 'pull', semantic.MODEL], env=env, check=True)
    semantic.embed(['search_query: setup check'])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vault', type=Path, help='Notes folder; defaults to ~/PersonalVault or the encrypted image when --image is supplied')
    parser.add_argument('--image', type=Path, help='Optional encrypted macOS disk image (must already be open)')
    parser.add_argument('--mode', choices=['full', 'light'], default='full', help='Full: semantic and keyword search (default); light: keyword only')
    parser.add_argument('--connect', choices=['codex', 'claude', 'antigravity'], action='append', default=[], help='Register with an installed agent (repeatable)')
    parser.add_argument('--no-daily-updates', action='store_true', help='Do not install a daily update check')
    opts = parser.parse_args()
    try:
        image = opts.image.expanduser().resolve() if opts.image else None
        root = (opts.vault or (DEFAULT_MOUNT / 'notes' if image else DEFAULT)).expanduser().resolve()
        if image:
            require_open(image, root.parent)
        root = initialize(root)
        if opts.mode == 'full':
            ensure_ollama()
        mode_file = root / '.search-mode'
        mode_file.write_text(opts.mode, encoding='utf-8')
        os.chmod(mode_file, 0o600)
        success = all([connect(agent, root, image) for agent in dict.fromkeys(opts.connect)])
        if not opts.no_daily_updates:
            _, message = updates.install_schedule()
            print(message)
    except (OSError, ValueError, subprocess.SubprocessError, semantic.SearchUnavailable) as exc:
        print('Setup stopped:', exc, file=sys.stderr)
        return 1
    print('Next: open a new AI session and follow docs/FIRST-WALKTHROUGH.md.')
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
