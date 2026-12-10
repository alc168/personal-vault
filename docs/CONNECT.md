# Connect your assistants

The starter runs a local MCP server over standard input/output. The client launches it; you do not need to keep a terminal window open. The starter folder and its Python interpreter must remain at their registered paths. Re-register if they move.

## Codex, Claude Code and Antigravity

From the starter folder, run one or both:

```sh
python3 setup.py --connect codex
python3 setup.py --connect claude
python3 setup.py --connect antigravity
```

To choose a different vault location, include `--vault "$HOME/Some Folder/MyVault"` each time you connect an assistant. All assistants must point at the same folder to share continuity. `--connect claude` uses user scope so it is available beyond one project. `--connect antigravity` adds an entry to `~/.gemini/config/mcp_config.json`, preserving existing JSON entries; if that file is invalid or already has a `personal-vault` entry it stops without replacing it. The setup does not replace an existing `personal-vault` registration; inspect existing settings with `codex mcp get personal-vault` or `claude mcp get personal-vault`. Use the respective client's documented removal command only when you intend to replace it.

Start a **new session** and ask: “Use the personal-vault MCP server's `vault_status` tool to check my vault.” A setup command reporting success means configuration was written; the tool call in a new session confirms the connection. If another client is also connected, repeat the check there. Depending on the client, MCP tools may require approval or appear in a tool selector.

The registration syntax follows the official [Codex MCP documentation](https://developers.openai.com/codex/mcp) and [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp). For Antigravity, use its MCP Servers or Settings > Customizations panel to refresh and inspect the connection; see [Google’s setup guide](https://codelabs.developers.google.com/getting-started-agy-ide). Commands and UI may change.

## Other coding agents

A client that supports **local stdio MCP** can launch the same server. Point its MCP configuration to:

- **Command:** the absolute path to your Python 3.9+ executable, as shown by `python3 -c 'import sys; print(sys.executable)'`.
- **Arguments:** the absolute path to `personal_vault/server.py`, then `--vault`, then the absolute path of your private vault.

For example, a client using an `mcpServers` JSON configuration may accept this shape (replace **all** example paths):

```json
{
  "mcpServers": {
    "personal-vault": {
      "command": "/absolute/path/to/python3",
      "args": ["/absolute/path/to/starter/personal_vault/server.py", "--vault", "/absolute/path/to/PersonalVault"]
    }
  }
}
```

Configuration formats and local MCP support differ. Follow the client's documentation, restart it, and perform the `vault_status` check. A web-only chat cannot directly launch this local process.

## Troubleshooting

- **Python missing or too old:** install Python 3.9+ and repeat setup. On macOS, `python3` may prompt for Apple developer tools.
- **Tool missing:** start a new session, check the server is enabled and approved in the client, and inspect its MCP configuration.
- **Server fails:** check that the Python executable, starter folder and private vault paths still exist. Run `python3 setup.py --vault /your/vault/path` to check initialization. This will not overwrite existing notes.
- **Existing registration:** inspect it first. Setup deliberately does not replace it, so it may point to a different folder or server.
- **Found nothing:** keyword search matches words, not meanings. Try fewer words, then list notes. The assistant should use `vault_list`, `vault_search`, and `vault_read`.
- **Not actually connected:** don't mistake a plausible AI response for a tool test. Ask the assistant to call `vault_status` and show the result, then save and retrieve a sample in separate sessions.
