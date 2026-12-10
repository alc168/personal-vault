# Privacy and backup

Your vault is a local folder of Markdown files. It isn't a password manager or an encrypted container. No notes are uploaded by the vault server itself, but a connected assistant can send what it reads to its AI provider or store it in conversation history. Check each product's settings, and do not store secrets such as passwords or recovery codes here.

On macOS, enable FileVault if you want disk encryption at rest. Your unlocked account and software running under it can still access your vault. The server allows connected clients to read and append notes, so only connect apps you trust and review what you save. File permissions are a basic safeguard, not isolation from your own account.

Set up an encrypted backup that includes your chosen vault folder, and periodically verify you can restore it. This starter does not configure a backup, sync or version history. A copy on the same laptop alone won't protect against loss or damage. Cloud sync and backup providers have their own privacy and retention policies.

The public starter and your private vault are separate. Do not put personal notes in the starter repo, attach the private folder to a public remote, or share logs containing note contents. Do not place your private vault inside any Git repository you plan to publish. You may edit notes yourself; old information can be corrected or clearly dated. Review important information for accuracy.
