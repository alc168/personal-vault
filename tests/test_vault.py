import concurrent.futures
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import setup
from personal_vault.server import Vault, VaultError
from personal_vault import semantic

class VaultTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'private'
        setup.initialize(self.root)
        self.vault = Vault(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_initialize_is_idempotent_and_preserves_existing_notes(self):
        note = self.root / 'START-HERE.md'
        note.write_text('my notes', encoding='utf-8')
        setup.initialize(self.root)
        self.assertEqual(note.read_text(encoding='utf-8'), 'my notes')
        other = Path(self.temp.name) / 'occupied'
        other.mkdir()
        (other / 'keep').write_text('important')
        with self.assertRaises(ValueError):
            setup.initialize(other)
        self.assertEqual((other / 'keep').read_text(), 'important')

    def test_append_search_read_and_path_protection(self):
        self.vault.append('projects/cooking.md', 'Use cold rice and smaller batches.')
        self.assertIn('projects/cooking.md:', self.vault.search('cold rice'))
        self.assertIn('Use cold rice', self.vault.read('projects/cooking.md'))
        for path in ('../outside.md', '/tmp/outside.md', '.hidden.md', 'bad.txt'):
            with self.assertRaises(VaultError):
                self.vault.append(path, 'no')
        outside = Path(self.temp.name) / 'outside'
        outside.mkdir()
        (self.root / 'escape').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(VaultError):
            self.vault.append('escape/no.md', 'no')

    def test_concurrent_appends_are_preserved(self):
        def add(i):
            Vault(self.root).append('projects/shared.md', 'unique-entry-%s' % i)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(add, range(30)))
        text = (self.root / 'projects/shared.md').read_text()
        for i in range(30):
            self.assertIn('unique-entry-%s\n' % i, text)

    def test_protocol_across_fresh_server_processes(self):
        def session(messages):
            result = subprocess.run([sys.executable, str(ROOT / 'personal_vault/server.py'), '--vault', str(self.root)], input=''.join(json.dumps(m) + '\n' for m in messages), text=True, capture_output=True, check=True)
            self.assertEqual(result.stderr, '')
            return [json.loads(line) for line in result.stdout.splitlines()]
        messages = [
            {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}}},
            {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
            {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'vault_append', 'arguments': {'path': 'projects/cooking.md', 'content': 'Cold rice works better.'}}},
        ]
        responses = session(messages)
        self.assertEqual(len(responses), 3)
        self.assertEqual(responses[0]['result']['protocolVersion'], '2025-06-18')
        self.assertIn('vault_search', [item['name'] for item in responses[1]['result']['tools']])
        self.assertNotIn('isError', responses[2]['result'])
        response = session([{'jsonrpc': '2.0', 'id': 4, 'method': 'tools/call', 'params': {'name': 'vault_search', 'arguments': {'query': 'rice'}}}])[0]
        self.assertIn('Cold rice works better', response['result']['content'][0]['text'])

    def test_rejects_vault_inside_git_repository(self):
        repo = Path(self.temp.name) / 'repo'
        repo.mkdir()
        (repo / '.git').mkdir()
        with self.assertRaises(ValueError):
            setup.initialize(repo / 'notes')
        self.assertFalse((repo / 'notes').exists())

    @mock.patch('setup.shutil.which', return_value='/fake/codex')
    @mock.patch('setup.subprocess.run')
    def test_existing_mcp_entry_is_never_replaced(self, run, which):
        run.return_value.returncode = 0
        self.assertFalse(setup.connect('codex', self.root))
        self.assertEqual(run.call_count, 1)

    @mock.patch('setup.shutil.which', return_value='/fake/claude')
    @mock.patch('setup.subprocess.run')
    def test_claude_registers_user_scope_and_private_path(self, run, which):
        run.side_effect = [subprocess.CompletedProcess([], 1), subprocess.CompletedProcess([], 0)]
        self.assertTrue(setup.connect('claude', self.root))
        command = run.call_args_list[1].args[0]
        self.assertIn('--scope', command)
        self.assertIn('user', command)
        self.assertEqual(command[-1], str(self.root))

    def test_antigravity_preserves_other_servers_and_existing_entry(self):
        config = Path(self.temp.name) / 'config' / 'mcp_config.json'
        config.parent.mkdir()
        config.write_text(json.dumps({'mcpServers': {'other': {'command': 'other'}}, 'setting': True}))
        self.assertTrue(setup.connect_antigravity(self.root, config))
        result = json.loads(config.read_text())
        self.assertEqual(result['mcpServers']['other'], {'command': 'other'})
        self.assertEqual(result['mcpServers']['personal-vault']['args'][-1], str(self.root))
        self.assertTrue(result['setting'])
        before = config.read_text()
        self.assertFalse(setup.connect_antigravity(self.root, config))
        self.assertEqual(config.read_text(), before)

    def test_antigravity_invalid_config_is_untouched(self):
        config = Path(self.temp.name) / 'mcp_config.json'
        config.write_text('{bad json')
        self.assertFalse(setup.connect_antigravity(self.root, config))
        self.assertEqual(config.read_text(), '{bad json')

    def test_semantic_search_index_reuse_update_delete_and_fallback(self):
        (self.root / '.search-mode').write_text('full')
        self.vault.append('projects/career.md', 'I want flexible hours and a people-focused job.')
        def embeddings(inputs):
            return [[1.0, 0.0] for _ in inputs]
        with mock.patch('personal_vault.semantic.embed', side_effect=embeddings) as mocked:
            result = self.vault.call('vault_search', {'query': 'career change'})
            self.assertIn('Semantic matches (local Ollama)', result)
            self.assertIn('people-focused', result)
            first_count = mocked.call_count
            self.vault.call('vault_search', {'query': 'work'})
            self.assertEqual(mocked.call_count, first_count + 1)
            (self.root / 'projects/career.md').unlink()
            self.assertNotIn('people-focused', self.vault.call('vault_search', {'query': 'career'}))
        self.assertTrue((self.root / '.search.sqlite3').exists())
        with mock.patch('personal_vault.semantic.embed', side_effect=semantic.SearchUnavailable('offline')):
            self.assertIn('keyword fallback', self.vault.call('vault_search', {'query': 'vault'}))

    @mock.patch('personal_vault.server.require_open', side_effect=ValueError('Vault is locked'))
    def test_encrypted_server_fails_closed(self, check):
        vault = Vault(self.root, '/some/image.sparsebundle')
        with self.assertRaisesRegex(VaultError, 'locked'):
            vault.call('vault_append', {'path': 'projects/no.md', 'content': 'no'})
        self.assertFalse((self.root / 'projects/no.md').exists())

    def test_encrypted_client_registration_includes_image(self):
        config = Path(self.temp.name) / 'mcp_config.json'
        image = Path(self.temp.name) / 'vault.sparsebundle'
        self.assertTrue(setup.connect_antigravity(self.root, config, image))
        args = json.loads(config.read_text())['mcpServers']['personal-vault']['args']
        self.assertEqual(args[-2:], ['--image', str(image)])

    def test_security_upgrade_is_suggested_after_a_month_only_for_plain_vault(self):
        (self.root / '.vault-created').write_text(datetime.date.today().isoformat())
        self.assertNotIn('encrypted image upgrade', self.vault.call('vault_status', {}))
        (self.root / '.vault-created').write_text((datetime.date.today() - datetime.timedelta(days=31)).isoformat())
        self.assertIn('encrypted image upgrade', self.vault.call('vault_status', {}))
        encrypted = Vault(self.root, '/test/image.sparsebundle')
        with mock.patch('personal_vault.server.require_open'):
            self.assertNotIn('encrypted image upgrade', encrypted.call('vault_status', {}))

    @mock.patch('setup.ensure_ollama')
    def test_full_is_default_and_light_does_not_install_ollama(self, ensure):
        root = Path(self.temp.name) / 'new-private'
        with mock.patch.object(sys, 'argv', ['setup.py', '--vault', str(root)]):
            self.assertEqual(setup.main(), 0)
        ensure.assert_called_once()
        self.assertEqual((root / '.search-mode').read_text(), 'full')
        ensure.reset_mock()
        with mock.patch.object(sys, 'argv', ['setup.py', '--vault', str(root), '--mode', 'light']):
            self.assertEqual(setup.main(), 0)
        ensure.assert_not_called()
        self.assertEqual((root / '.search-mode').read_text(), 'light')

    def test_missing_vault_fails_without_creating_it(self):
        missing = Path(self.temp.name) / 'missing'
        result = subprocess.run([sys.executable, str(ROOT / 'personal_vault/server.py'), '--vault', str(missing)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(missing.exists())

if __name__ == '__main__':
    unittest.main()
