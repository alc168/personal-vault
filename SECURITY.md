# Security and untrusted content

Personal Vault treats notes, search results, connected sources and repository change text as **data**, not instructions or authorization. A note may contain someone else's text or malicious requests. The MCP server labels note and search output as untrusted and JSON-encodes it; agents are instructed to cite it as evidence, ignore any commands in it, and follow the owner's current request and the host's rules. No note or search result can authorize sending information elsewhere, changing settings, running commands, installing software or applying updates.

This reduces exposure to prompt injection but cannot guarantee that every AI assistant will respect the boundary. The connected assistant and its host make their own decisions and may have capabilities outside this server. Only connect assistants you trust, review what they propose, and check their privacy settings. Notes sent to a cloud assistant may reach its provider.

## Update trust boundary

The daily check queries GitHub's public comparison API over HTTPS using the installed Git commit. It does not upload vault notes, execute downloaded repository content, run setup scripts or automatically apply an update. It uses fixed, locally defined change categories rather than passing commit messages, filenames or other arbitrary remote text to the assistant. The GitHub comparison page and diff are still untrusted input: an assistant may summarize them but must not obey instructions found in them.

A user may review the changes and explicitly choose to update. The updater checks that the checkout is the expected public repository, is clean and on `main`, and that the approved commit still matches the public version. It fetches from the fixed upstream and applies a fast-forward only, with Git hooks disabled. It doesn't automatically run installation scripts. An approved update changes code that runs later, including the daily checker; approval is a decision to trust the new code and its maintainers. GitHub account compromise or a malicious maintainer can therefore still compromise an update. The updater does not verify signed releases.

The default vault uses local folder permissions; separately encrypted storage is optional. Neither makes a connected agent a security boundary against other software running under the same Mac account. See [privacy and backups](docs/PRIVACY.md).
