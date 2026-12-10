# Connect your assistants

From the starter folder, choose the clients you want:

```sh
python3 setup.py --connect codex --connect claude --connect antigravity
```

Omit clients you don't use. Full mode is the default and sets up local semantic search. Use `--mode light` for keyword-only search if resources are tight. To upgrade from light later, run `python3 setup.py --mode full`; existing client connections remain unchanged.

Claude Code uses user scope. Antigravity uses `~/.gemini/config/mcp_config.json` and preserves other entries. Setup will not replace an existing `personal-vault` connection; inspect it before deliberately removing or reconfiguring it. Connections are tied to the starter and vault paths. To use a custom personal folder, pass `--vault PATH`; use the same path with every client.

Restart each assistant or refresh its MCP connections. Ask it to call `vault_status` in a new session; in full mode, also search and check that the result says local semantic search was used. A configuration being written alone doesn't verify a live connection.

If you choose the optional separate encrypted vault described in PRIVACY.md, open it first, then use `--image "$HOME/PersonalVault.sparsebundle"` when connecting. It defaults to notes at `/Volumes/PersonalVault/notes`. For custom image/mount paths, create/open with `vault.py --image PATH --mount MOUNT` and run `setup.py --image PATH --vault MOUNT/notes`. The server checks the expected encrypted image before each operation and refuses access if it is locked.

The syntax follows [Codex](https://developers.openai.com/codex/mcp), [Claude Code](https://code.claude.com/docs/en/mcp) and [Google Antigravity](https://codelabs.developers.google.com/getting-started-agy-ide). Other local stdio MCP clients can use an absolute Python executable and arguments `personal_vault/server.py --vault /absolute/path/to/PersonalVault`. For the optional encrypted image also add `--image /absolute/path/to/PersonalVault.sparsebundle` and use the mounted notes path. Web-only chats cannot directly launch this local process.

## Troubleshooting

- **Semantic unavailable:** open Ollama and ensure the model was downloaded, then retry setup in full mode. Search clearly reports keyword fallback. If resources are tight, use `--mode light`.
- **No Homebrew:** install Ollama from its official macOS download page and open it, then retry setup. macOS may ask for permission.
- **Tool missing:** start a new session, confirm the MCP server is enabled, inspect its configuration, and check that the starter, Python and vault paths still exist.
- **Existing registration:** setup leaves it unchanged; inspect and deliberately reconfigure it if it points to a different vault.
- **Optional encrypted image locked:** open it using `python3 vault.py open` yourself in Terminal, then retry. Never type the password into chat. If an image will not close, stop the process using it; don't force-eject during writes.
