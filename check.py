"""Check the directory without importing plugins unless explicitly requested."""
import argparse
import ast
from graphlib import TopologicalSorter
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parent


def require(value, message):
    if not value:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON key')
    return result


def read(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def validate():
    entries = read(ROOT / '.claude-plugin/marketplace.json')['plugins']
    plugins = ROOT / 'plugins'
    require(not plugins.is_symlink(), 'plugins must be a real directory')
    for path in plugins.rglob('*'):
        require(not path.is_symlink(), f'unexpected symlink: {path}')
        if path.suffix == '.py':
            ast.parse(path.read_bytes(), filename=str(path))
        elif path.suffix == '.json':
            read(path)
    graph, providers, specs = {}, {}, {}
    for row in entries:
        name = row['name']
        require(re.fullmatch(r'[a-z][a-z0-9_-]*', name) and name not in specs, f'invalid or duplicate: {name}')
        require(row['source'] == f'./plugins/{name}', f'{name}: unexpected source')
        directory = plugins / name
        spec = read(directory / 'conch-plugin.json')
        require(row.keys() <= {'name', 'source', 'description', 'version', 'category', 'dependencies'},
                f'{name}: unsupported directory fields')
        for key in ('name', 'description', 'version'):
            require(isinstance(spec[key], str) and spec[key].strip() and spec[key].isprintable()
                    and spec[key] == row[key], f'{name}: invalid or mismatched {key}')
        if 'category' in row:
            require(isinstance(row['category'], str) and row['category'].isprintable(), f'{name}: invalid category')
        for record, key in [(row, 'dependencies'), (spec, 'permissions'), (spec, 'requires'), (spec, 'provides'),
                            (spec, 'supervises')]:
            values = record.get(key, [])
            require(isinstance(values, list) and all(isinstance(v, str) and v.strip() and v.isprintable()
                                                    for v in values), f'{name}: invalid {key}')
            if key in ('requires', 'provides'):
                require(all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:/-]*@[1-9][0-9]*', v) for v in values),
                        f'{name}: capabilities need a version')
        require(type(spec['api']) is int and spec['api'] == 1, f'{name}: unsupported API')
        require(spec['permissions'] and (directory / 'config.example').is_file(), f'{name}: disclose access and setup')
        require(spec['native'] == 'plugin.py' and (directory / 'plugin.py').is_file(), f'{name}: missing entry point')
        specs[name] = spec
        graph[name] = set(row.get('dependencies', []))
        for cap in spec.get('provides', []):
            require(cap not in providers, f'conflicting providers: {cap}')
            providers[cap] = name
    require(specs and set(specs) == {p.name for p in plugins.iterdir() if p.is_dir()}, 'directory and index disagree')
    for name, spec in specs.items():
        require(graph[name] <= specs.keys(), f'{name}: unknown dependency')
        for cap in spec.get('requires', []):
            require(providers.get(cap) in graph[name], f'{name}: missing dependency for {cap}')
    return list(TopologicalSorter(graph).static_order())


def activate(names):
    with tempfile.TemporaryDirectory() as home:
        os.environ.update(HOME=home, XDG_CONFIG_HOME=home + '/config', XDG_DATA_HOME=home + '/data',
                          XDG_STATE_HOME=home + '/state', XDG_CACHE_HOME=home + '/cache')
        os.chdir(home)
        from conch import plugin_store, plugins
        for name in names:
            source = f'{name}@{ROOT}'
            info = plugin_store.inspect_plugin(source)
            require(not info['unsupported'], info['unsupported'])
            installed = plugin_store.install(source)
            require(not installed['enabled'] and installed['digest'] == info['digest'], 'unexpected installed snapshot')
            plugin_store.enable(name, trust=True)
        plugins.load_builtin_plugins()
        require(not plugins.plugin_errors(), plugins.plugin_errors())
        for name in names:
            require(plugins.active_plugin(name), f'{name}: failed to activate')
        for command, owner in [('/compile', 'works'), ('/capitol', 'works'), ('/ebay', 'ebay')]:
            require(plugins.slash_handler(command) and plugins.plugin_owner('command', command) == owner, command)
        from conch.ebay.listing import ebay_pack
        require(ebay_pack().name == 'ebay-listing', 'listing pack missing')
        for name in reversed(names):
            plugin_store.disable(name)
            plugin_store.uninstall(name)
        require(not plugin_store.list_plugins(), 'uninstall incomplete')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--activate', action='store_true', help='execute reviewed native Python in a temporary home')
    args = parser.parse_args()
    order = validate()
    if args.activate:
        activate(order)
    print('Catalog OK:', ', '.join(order))
