# Personal Vault setup tutorial

This guide explains how to set up your vault, connect assistants and try it for the first time. If you prefer, paste the prompt in the [README](README.md) into your coding assistant and let it guide you through the steps.

## What you need

- A Mac and Python 3.9 or later. If Python isn't installed, your coding assistant can help you install it; macOS may offer its developer tools.
- Claude Code, Codex or Google Antigravity, or another coding assistant that supports a local MCP server. Each assistant has its own account, usage limits and installation requirements.
- Internet for the initial downloads and enough free disk space. Keep the starter folder in a stable location after setup: the assistants launch its server from there.

The recommended **full** setup includes local search by meaning as well as keywords. It uses Ollama and downloads a local embedding model of about 274 MB, in addition to Ollama itself. Ollama currently requires macOS Sonoma 14 or later. If resources or compatibility are a concern, choose **light** setup, which uses keyword search without Ollama. Both options use a private folder in your Mac account and support the same assistant connections.

## Guided setup

1. Open Claude Code, Codex or Antigravity and ask:

   > Set up my personal vault using https://github.com/alc168/personal-vault and show me how to use it.

   The assistant should clone this repository, read [the guide for setup assistants](SETUP-FOR-AGENTS.md), explain the full and light options, and ask which assistants you want connected.
2. Choose full or light. In full mode, setup reuses an existing local Ollama installation. If Ollama is missing, it installs it through Homebrew if available; otherwise, install it from the [official macOS download page](https://ollama.com/download/mac), open the app, and retry. Setup downloads the model once and won't silently switch to light mode if something fails. macOS may ask you to approve installation.
3. After the connections are configured, start a **new session** in each assistant. Ask it to use the `vault_status` tool. A configuration being saved doesn't by itself prove the connection is working.
4. Your assistant should now begin the [guided first lesson](docs/FIRST-WALKTHROUGH.md). It will ask if it may look for useful ideas, agree a source with you, show you a note to approve, and walk you through questioning it in fresh sessions. In full mode, try asking about the same idea in different words; try a second connected assistant if you have one.

Your notes and search index are stored in `~/PersonalVault` by default, outside the public starter repository. Each assistant needs its own connection. A web-only chat cannot directly launch the local server.

## Terminal setup

From your cloned starter folder, connect the assistants you want:

```sh
python3 setup.py --connect codex --connect claude --connect antigravity
```

Omit any you don't use. Full search is the default. Add `--mode light` if you want keyword-only search. You can use `--vault PATH` to choose a different personal folder; use the same path for each assistant. See [connecting assistants](docs/CONNECT.md) for custom paths, configuration and troubleshooting.

## Using your vault

At the end of a useful conversation, try:

> “What is worth saving for next time? Show me a short note before you save it.”

In a later conversation, try:

> “Search my vault for my notes about this and catch me up.”

The vault doesn't automatically record every conversation. Review what the assistant saves, and ask it to use your vault when you want continuity. The starter includes local keyword and semantic search; if local semantic search is unavailable, it reports that it is using keyword search instead.

## Updates

Setup enables a daily macOS background check for updates to this starter. It runs while you're logged in; if the Mac is off or the network is unavailable, the check can be delayed. It contacts GitHub with the installed starter's commit ID, not your vault notes. If a new version is available, a macOS notification prompts you to ask your assistant what changed. Your assistant can review the comparison and explain the changes before asking whether you want to update. **Updates are never applied automatically.**

To check manually, run `python3 update.py check` or ask your assistant to check for a Personal Vault update. To disable or re-enable daily checks, run `python3 update.py disable` or `python3 update.py enable`. To skip enabling them during setup, add `--no-daily-updates`. Automatic checks require a Git clone of the original public starter; downloaded ZIPs can check the repository manually. If an update cannot be applied cleanly, the updater leaves local changes alone.

If you approve an update, the assistant can run the `update.py apply --expected` command shown by the check with the exact version you reviewed. The updater confirms the approved version still matches, checks for local changes, and performs a fast-forward update without running setup scripts. Restart the assistant afterward. Updated code, including the update checker, may run in future. See [security and untrusted content](SECURITY.md).

## Privacy and backups

By default, your notes are ordinary files in a folder restricted to your Mac account. Software running under that account and connected assistants may be able to access them. Enable FileVault for disk encryption at rest and arrange an encrypted backup; this starter doesn't configure backups or syncing. Don't store passwords or recovery keys in your notes.

Local semantic search sends passages and queries to Ollama on your own Mac. When an assistant reads a note, it may send its contents to the AI provider or retain them in conversation history, depending on the service and your settings. Choose what you're comfortable sharing.

A separately encrypted vault is an **optional later upgrade**. After 30 days, a vault status check can suggest it; it isn't set up automatically. See [privacy, backup and the optional encrypted vault](docs/PRIVACY.md) for the upgrade, password, Keychain and migration steps.

The project is an early starter. It does not provide automatic backups, account sync or version history. Test it with sample information and verify your backups before relying on it for anything important.
