# Conch plugins

A directory of optional, native plugins for the [Conch AI shell](https://github.com/detournement/conch). Each plugin includes its source, permissions and configuration example. You don't need either plugin to use Conch.

**[Submit a plugin](CONTRIBUTING.md)** · [Open a pull request](https://github.com/detournement/conch-plugins/compare) · [Browse source](plugins)

Search the reviewed directory from Conch v1.1.1 or later with `conch plugin browse` or `/plugin browse`. For example, `conch plugin browse listings` searches descriptions as well as names. The displayed inspection commands use a fixed commit. Browsing does not install or enable anything.

| Plugin | What it adds | Requirements |
| --- | --- | --- |
| [Works (Capitol)](plugins/works) | `/capitol` to inspect and supervise runs; `/compile` to draft a workflow for review. Includes workflow, documentation and frontend skills. | [Capitol gateway, org and agent](plugins/works/config.example). Admin actions require separate opt-in. |
| [eBay](plugins/ebay) | `/ebay` to draft a sandbox listing from photos, answer questions, review the revision and approve publication. Optional folder and channel intake. | Works from **the same directory revision**, [seller settings](plugins/ebay/config.example) and [listing workflows](plugins/ebay/packs/ebay-listing). |

**Compatibility:** requires a Conch build with `conch plugin --help` and native API 1. These plugins use Conch's Python runtime integrations, not Claude Code. Older releases without the plugin manager cannot install them. The directory supplies the client code, not credentials, a Capitol deployment or an eBay seller account.

## Inspect and install

Choose a revision in [commits](https://github.com/detournement/conch-plugins/commits/main/) and review the files you intend to enable. For a local checkout:

```sh
git clone https://github.com/detournement/conch-plugins.git
cd conch-plugins
conch plugin inspect works@.
conch plugin install works@.
conch plugin inspect works
```

Check the installed digest and permissions. **Enabling runs native Python with your account's full access.** Installation alone does not grant trust. If you trust that exact snapshot:

```sh
conch plugin enable works --trust
```

For eBay, stay in the same checkout and use the same process:

```sh
conch plugin inspect ebay@.
conch plugin install ebay@.
conch plugin inspect ebay
```

After review, run `conch plugin enable ebay --trust`. Restart Conch and any running daemon. Check `conch plugin list`. In Conch, try `/capitol pack list` and, with a configured sandbox, `/ebay photo.jpg -- paperback, light wear`. Channel and folder publication still requires approval.

### Pin the remote source instead

From a reviewed checkout, use the **same full commit** for both plugins. This reads the committed files on GitHub, not local edits:

```sh
directory="https://github.com/detournement/conch-plugins.git#$(git rev-parse HEAD)"
conch plugin inspect "works@$directory"
conch plugin inspect "ebay@$directory"
```

Use `install` instead of `inspect` to stage each reviewed source. As above, inspect the installed copies, then enable Works first. Don't mix checkout and HTTPS sources.

## Update or remove

Finish pending work first. To change pins, set `directory` to the newly reviewed revision, inspect both sources and run:

```sh
conch plugin disable ebay
conch plugin update "works@$directory" --trust
conch plugin update "ebay@$directory" --trust
```

To return to a previous snapshot, use `conch plugin rollback NAME --trust` if the plugin's contents changed. Keep the pair together: disable eBay before changing Works and restore matching sources before enabling eBay. To remove both, disable and uninstall eBay before Works. Uninstalling does not erase settings or credentials. Restart Conch and the daemon after changes.

## Contribute

Contributions are welcome by pull request only. Read [the submission and review guide](CONTRIBUTING.md). The catalog check and maintainer approval are required before merge. Passing CI or appearing in this directory does not sandbox a plugin.

Add a self-contained `plugins/<name>/` directory and an entry in [the marketplace index](.claude-plugin/marketplace.json). Include a `conch-plugin.json` manifest, declare permissions, capabilities and dependencies, and provide an example with no secrets. Keep registration free of side effects. Preserve upstream notices when distributing code.

Run `python3 check.py` for offline catalog validation (Python 3.9+). To check runtime loading after reviewing the code, run `python3 check.py --activate` with a compatible Conch installed in that Python environment. This executes native plugins with temporary settings, not in a sandbox. No provider login is needed.
