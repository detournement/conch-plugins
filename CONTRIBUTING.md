# Submit a Conch plugin

Anyone can [fork this repository](https://github.com/detournement/conch-plugins/fork) and open a pull request against `main`. No direct pushes. A plugin appears in `conch plugin browse` only after the catalog check passes and the maintainer reviews and merges the change. Approval is dismissed when the proposed code changes. A passing check is not approval.

## Prepare a submission

1. Create a branch on your fork. Submit one plugin or one update per pull request. Keep the diff limited to `plugins/<name>/` and `.claude-plugin/marketplace.json`.
2. Start with the [Conch SDK](https://github.com/detournement/conch#author-a-native-plugin) and [word-report example](https://github.com/detournement/conch/tree/main/examples/word-report). Use a unique lower-case name beginning with a letter, followed by letters, digits, `_` or `-`. Include `plugin.py`, `conch-plugin.json`, a README with setup and an example, and a safe `config.example` (say if no setup is needed). Include the code's license or upstream notice. Do not vendor dependencies, binaries, links, secrets or private data.
3. Use native API 1 and declare every permission in the manifest. Include credentials, data read or written, network destinations, extra processes, costs and external effects. Registration must only register callbacks. Require confirmation for consequential actions. Native code runs with the user's permissions, not in a sandbox.
4. Add an index entry with matching `name`, `description` and `version`, plus `source` set to `./plugins/<name>`. Set `dependencies` to the names of any plugins required in this directory. Declare the matching versioned capabilities in `requires` and `provides` in the plugin manifests. Bump the version when changing a published plugin.
5. Run `python3 -I check.py` from the root. With Conch installed, try `conch plugin browse --source .` and `conch plugin inspect NAME@.` using your plugin's name. Exercise normal use, denial, missing credentials and uninstall in an isolated environment **without real accounts or data**. Include the commands and results. Never enable untrusted code on your workstation.
6. [Open a pull request](https://github.com/detournement/conch-plugins/compare) from your fork. Respond to review comments on that branch. First-time contributors may need approval before GitHub runs CI.

## Maintainer review

Review the entire diff, including manifests, templates, bundled files and changes to existing entries. Verify origin and distribution rights, minimize privileges, check that failure and denial paths cannot cause effects, and reproduce the tests in isolation. Never give contributor workflows write tokens, deployment secrets or access to real accounts. Decline opaque, unrelated or unverifiable changes. Approve only the final reviewed revision; require a fresh review after edits. Directory review does not replace the user's decision to trust an installed snapshot.
