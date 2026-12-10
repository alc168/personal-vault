# Personal Vault

## Keep your thinking going, even when you change AI

You use an AI assistant to think through a career move, build a project or plan a trip. Then you reach a usage limit, your allowance runs out, or you want to try another model. The next assistant doesn't necessarily know the useful thinking you've already done, so you spend time—and potentially more of your allowance—explaining it all again.

**Personal Vault gives you a memory you can carry between compatible AI assistants, from one month to the next.** It keeps the useful context you choose as readable notes on your Mac: your goals, decisions, reasons, progress and open questions. A connected assistant can search those notes and help you continue where you left off.

You can use it with free or paid models and switch as your needs or allowances change. The vault does not increase or bypass any service's usage limits, and each service has its own prices, availability and chat-history rules. The benefit is that your previous thinking can stay useful across them.

### Imagine this

In January, you use one assistant to explore a career move. At the end, you say:

> Save the useful takeaways in my vault: what I'm looking for, the options I'm considering and the questions I still have. Show me the note first.

In February, you've reached that service's limit, or simply want to try another assistant. In a new session with a second connected coding agent, you say:

> Search my vault for my career notes. Catch me up on my thinking so far, and help me assess this new role.

The second assistant reads the note and continues from there. You haven't lost the value of the work you did with the first model. You can do the same with creative projects, life admin, learning, family recipes and travel plans.

Your notes belong to you. You can read and edit them without AI, choose what to save and which assistants can connect, and take your notes with you. This starter is free and doesn't require an account or an API key of its own; the assistants you use may have their own requirements.

## Set it up with your coding assistant

You need a Mac, Python 3.9+, and Claude Code, Codex or Google Antigravity. The full setup uses [Ollama](https://ollama.com/download/mac) and a local embedding model (about 274 MB). Ollama currently requires macOS Sonoma 14 or later. Allow space for Ollama and the model, and an internet connection for the initial download. Your assistants may have their own requirements.

The **recommended full setup** provides local search by meaning and keywords. If this Mac is short on storage or memory, choose **light setup**: keyword search without Ollama or a model download. Both start with a private notes folder in your own Mac account; you can add a separately encrypted vault later.

1. Open a coding assistant and paste:

   > Clone https://github.com/alc168/personal-vault and help me set up my own Personal Vault. Read SETUP-FOR-AGENTS.md. Explain the full and light options and recommend full. Set it up in my Mac account, connect the assistants I choose, and walk me through a real example.

2. In full mode, setup uses existing Ollama if available. If missing, it installs Ollama using Homebrew when available; otherwise it directs you to the official installer. The model downloads once. Setup will not silently switch to light mode if installation fails.
3. Connect the assistants you choose, start a **new session**, and follow [your first walkthrough](docs/FIRST-WALKTHROUGH.md). Ask each assistant to use `vault_status` to verify its connection.

Your notes and local search index live in `~/PersonalVault` by default, separate from this starter. Keep the starter code in its cloned location because assistants launch its MCP server from there. Each assistant needs its own connection; web-only chat cannot launch this local server.

### Terminal setup

After cloning the repository:

```sh
python3 setup.py --connect codex
```

Replace `codex` with `claude` or `antigravity`, or repeat `--connect` for each. Add `--mode light` if resources are tight. See [connecting assistants](docs/CONNECT.md) for troubleshooting and custom paths.

Once the vault has been in use for a month, the assistant can suggest an **optional separately encrypted vault**. You decide whether you need it. The upgrade uses a macOS encrypted disk image and can use Keychain through macOS's unlock dialog when available. See [privacy and the optional upgrade](docs/PRIVACY.md).

## Everyday prompts

- “Search my vault for my plans for this project and catch me up.”
- “Help me decide what to do next using my notes, and tell me which notes you used.”
- “Save a short summary of what we decided, why, and what I need to do next.”
- “What has changed since my previous note? Add today's update without deleting the old one.”

It is not automatic recording. Ask to save useful context, check the summary, and explicitly ask a new session to use your vault. Agents may vary in how reliably they discover or use tools.

## Privacy, safety and backups

By default, notes and the search index are ordinary files in a folder restricted to your Mac account. They are accessible to software running under your account and to any connected assistant you authorize. Enable FileVault to encrypt the Mac's disk at rest and arrange an encrypted backup. This starter does not configure backups or syncing. Never save passwords or recovery keys in vault notes.

For extra protection when the vault is closed, you can later choose a separate encrypted disk image; see [privacy and the optional upgrade](docs/PRIVACY.md). In full mode, note passages are sent to Ollama on `127.0.0.1` for local embedding; the server does not send them to an embedding cloud service. A connected AI assistant may send notes it reads to its provider or retain them in conversation history. Check its privacy settings. No notes are shared with other family members automatically.

## What is MCP?

MCP is a standard way for a compatible assistant to use tools. Here, it lets an assistant find and add notes in *your* vault. Each app needs a one-time connection; the vault does not automatically become available to every app or every chat. See [connecting assistants](docs/CONNECT.md).

## Project status

This is an early macOS starter. It provides a private account folder by default, optional encrypted disk images, local semantic search in full mode, keyword fallback, and local stdio MCP. It does not include account sync, automatic backups or version history. Please test with sample information and a verified backup before relying on it for anything important.
