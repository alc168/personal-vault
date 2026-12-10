"""Optional macOS disk-image integration test; creates only disposable test data."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]

def run(args, **kwargs):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
    if result.returncode:
        raise RuntimeError('%s: %s' % (args, result.stderr.decode(errors='replace')))
    return result

def main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        image, mount = root / 'test.sparsebundle', root / 'mount'
        vault = mount / 'notes'
        password = b'disposable-test-password\n'
        run(['hdiutil', 'create', '-size', '64m', '-fs', 'APFS', '-volname', 'TestVault', '-type', 'SPARSEBUNDLE', '-encryption', 'AES-256', '-stdinpass', str(image)], input=password)
        run(['hdiutil', 'attach', '-mountpoint', str(mount), '-nobrowse', '-stdinpass', str(image)], input=password)
        try:
            mode = 'full' if '--full' in sys.argv else 'light'
            run([sys.executable, str(REPO / 'setup.py'), '--mode', mode, '--image', str(image), '--vault', str(vault)])
            proc = subprocess.Popen([sys.executable, str(REPO / 'personal_vault/server.py'), '--image', str(image), '--vault', str(vault)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            def call(number, name, arguments):
                proc.stdin.write(json.dumps({'jsonrpc':'2.0', 'id': number, 'method':'tools/call', 'params': {'name':name, 'arguments':arguments}}) + '\n')
                proc.stdin.flush()
                return json.loads(proc.stdout.readline())['result']
            assert not call(1, 'vault_append', {'path':'projects/demo.md', 'content':'A note for the encrypted disk test.'}).get('isError')
            assert 'encrypted disk test' in call(2, 'vault_search', {'query':'encrypted disk'})['content'][0]['text']
            if mode == 'full':
                result = call(4, 'vault_search', {'query': 'remember the private note'})
                assert 'Semantic matches (local Ollama)' in result['content'][0]['text'], result
                assert (vault / '.search.sqlite3').is_file()
            run(['hdiutil', 'detach', str(mount)])
            result = call(3, 'vault_append', {'path':'projects/demo.md', 'content':'must not write'})
            assert result.get('isError') and not mount.exists(), result
            proc.stdin.close()
            proc.wait(timeout=5)
            run(['hdiutil', 'attach', '-mountpoint', str(mount), '-nobrowse', '-stdinpass', str(image)], input=password)
            assert 'encrypted disk test' in (vault / 'projects/demo.md').read_text()
            assert 'must not write' not in (vault / 'projects/demo.md').read_text()
            print('Encrypted image create, mount, save, search, close, fail-closed and reopen passed.')
        finally:
            subprocess.run(['hdiutil', 'detach', str(mount)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if __name__ == '__main__':
    main()
