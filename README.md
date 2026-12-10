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

You need a Mac, Claude Code, Codex or Google Antigravity (or another coding assistant that can run local commands), and Python 3.9 or newer. No prior coding experience is assumed. If Python is missing, your assistant can explain how to install it; macOS may prompt you to install its developer tools.

1. Get this starter onto your Mac by cloning or downloading the repository. Keep the starter folder in a stable location: your assistant will launch its MCP server from there. If you move or delete it, reconnect the server.
2. Open that folder in your coding assistant. Paste this prompt:

> Help me set up my own Personal Vault using this repository. Read SETUP-FOR-AGENTS.md and guide me in plain English. Ask which coding assistants I use, create my vault outside this repository, connect the assistants I choose, and help me try the first walkthrough with a real topic I choose. Explain privacy and backup in a few sentences. Don't change unrelated settings or access someone else's vault.

3. Follow its prompts. You may need to approve commands, install Python or restart your assistant. Your private notes will be in `~/PersonalVault` by default, **outside this public starter repo**. You can choose another location.
4. Open a **new** assistant session after connecting. Follow [your first walkthrough](docs/FIRST-WALKTHROUGH.md) to save something useful and find it again.

If your assistant doesn't yet know how to get the repo, give it https://github.com/alc168/personal-vault and ask it to clone the repo to a stable location. Alternatively, download and unzip it yourself and open the folder in your assistant.

### Prefer the terminal?

From this starter folder:

```sh
python3 setup.py --connect codex
```

Use `--connect claude` for Claude Code or `--connect antigravity` for Google Antigravity; repeat the option to connect more than one. Omit `--connect` to create the vault without changing an assistant's configuration. See [connecting assistants](docs/CONNECT.md) for other MCP clients, custom locations and troubleshooting. Registration does not overwrite an existing server named `personal-vault`.

## Everyday prompts

- “Search my vault for my plans for this project and catch me up.”
- “Help me decide what to do next using my notes, and tell me which notes you used.”
- “Save a short summary of what we decided, why, and what I need to do next.”
- “What has changed since my previous note? Add today's update without deleting the old one.”

It is not automatic recording. Ask to save useful context, check the summary, and explicitly ask a new session to use your vault. Agents may vary in how reliably they discover or use tools.

## Privacy, safety and backups

Your notes are stored as **ordinary Markdown files** in your chosen private folder. This app does not independently encrypt them or create backups. Enable FileVault in macOS for disk encryption, use a strong Mac login and arrange an encrypted backup such as Time Machine. Anyone with access to your unlocked account, and any agent you connect, may be able to read or change the notes. Never store passwords or recovery keys in the vault.

When an AI assistant reads a note, the text may be sent to its provider, retained in chat history or logs, or included in a backup, depending on that product and your settings. Check its privacy settings and share only what you're comfortable sharing. There is no automatic syncing between computers or family members.

The MCP server runs locally as a process started by your assistant. It offers keyword search, line-numbered reads and dated append-only writes; it has no network service or telemetry. It is not a security boundary against software running as your user. Notes can be stale or mistaken: check important claims and decisions. See [privacy and backup](docs/PRIVACY.md).

## What is MCP?

MCP is a standard way for a compatible assistant to use tools. Here, it lets an assistant find and add notes in *your* vault. Each app needs a one-time connection; the vault does not automatically become available to every app or every chat. See [connecting assistants](docs/CONNECT.md).

## Project status

This is an early starter for macOS. Python 3.9+ and local stdio MCP support are required. It is intentionally small, uses Python's standard library, and does not include account sync, encrypted containers, semantic search or automatic version history. Please test with sample information before relying on it for anything important.
