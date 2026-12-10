# Privacy, backup and the optional encrypted vault

By default, your vault is a private folder, `~/PersonalVault`, containing readable Markdown notes and the local search index. Setup restricts the folder to your Mac account. Anyone using your unlocked account, including connected assistants and other software running under it, may be able to access the notes. The folder is not separately encrypted. Turn on FileVault if you want your Mac's disk encrypted when at rest, and use a strong account password. Never store passwords or recovery keys in the vault.

In full mode, the server sends passages and queries only to local Ollama on 127.0.0.1 for embeddings. The index stays in the vault folder. A connected cloud AI can send notes it reads to its provider or retain them in chat history; check each client's privacy settings. The server does not upload or sync your notes itself.

Arrange an encrypted backup of your vault and periodically test a restore. This project does not configure backup, syncing or version history. A copy on the same laptop alone will not protect against loss. Review backup and cloud providers' privacy settings.

## Optional upgrade: a separate encrypted vault

After you've used the vault for a while, you can choose an extra layer of protection: an AES-256 encrypted macOS sparse bundle. Its notes and search index are accessible only when the image is open. While open, software under your account can access it, and cloud assistants may receive anything they read. This upgrade is optional; the standard account folder remains usable.

1. Back up your existing vault. In your own macOS Terminal, from the starter folder, run `python3 vault.py create` and choose a new password. Never enter it into an AI chat. The encrypted image is `~/PersonalVault.sparsebundle` by default. Save its password in a password manager: this project cannot recover it.
2. Run `python3 vault.py open` in Terminal and enter the password there. Or run `python3 vault.py open --keychain` to open macOS's unlock dialog, where you may choose to remember it in Keychain if offered. Check `python3 vault.py status` after the dialog. Keychain convenience reduces separation from someone who can use your unlocked Mac account.
3. Run `python3 setup.py --image "$HOME/PersonalVault.sparsebundle"` (add `--mode light` if desired). Copy your Markdown notes from `~/PersonalVault` into `/Volumes/PersonalVault/notes`, preserving folder structure and avoiding overwrites. Do not copy the old search index; it will rebuild. Verify note contents and search after closing and reopening the image.
4. Existing MCP registrations still point to the old folder. Inspect, then deliberately remove and reconnect each client using `python3 setup.py --image "$HOME/PersonalVault.sparsebundle" --connect CLIENT`. See CONNECT.md. Test each client; do not silently overwrite an existing connection.
5. Keep the original folder until you have verified the encrypted vault and a separate encrypted backup, then decide how to handle the old folder and any backups or cloud copies. Deletion doesn't guarantee secure erasure. Close the image using `python3 vault.py close`; if busy, stop the process using it rather than force-ejecting it. Back up the image while closed and test a restore.
