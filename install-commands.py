#!/usr/bin/env python3
"""Install the commands in commands.tsv without changing shell/system settings."""
import argparse
import ast
import os
from pathlib import Path
import shlex
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin-dir', type=Path, default=Path.home() / '.local/bin')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    target = args.bin_dir.expanduser().absolute()
    plan = []
    for line in (root / 'commands.tsv').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        source_name, command = line.split('\t')
        source = root / source_name
        destination = target / command
        if not source.is_file() or not os.access(source, os.X_OK):
            parser.error(f'Missing or non-executable source: {source}')
        content = source.read_text()
        first = content.splitlines()[0]
        if 'python' in first:
            ast.parse(content, filename=str(source))
        elif 'bash' in first or '/sh' in first or not first.startswith('#!'):
            subprocess.run(['bash', '-n', str(source)], check=True)
        wrapper = None if first.startswith('#!') else (
            '#!/bin/bash\nexec bash ' + shlex.quote(str(source)) + ' "$@"\n'
        )
        if destination.exists() or destination.is_symlink():
            same_link = destination.is_symlink() and destination.resolve() == source
            same_wrapper = (wrapper is not None and destination.is_file()
                            and not destination.is_symlink()
                            and destination.read_text() == wrapper)
            if not same_link and not same_wrapper:
                parser.error(f'Refusing to overwrite existing command: {destination}')
        plan.append((source, destination, wrapper))
    if args.dry_run:
        print(f'Checked {len(plan)} commands; destination: {target}')
        return
    target.mkdir(parents=True, exist_ok=True)
    for source, destination, wrapper in plan:
        if destination.exists() or destination.is_symlink():
            continue
        if wrapper is None:
            destination.symlink_to(source)
        else:
            with destination.open('x') as output:
                output.write(wrapper)
            destination.chmod(0o755)
    print(f'Installed {len(plan)} commands in {target}')
    if str(target) not in os.environ.get('PATH', '').split(os.pathsep):
        print('Add this directory to PATH: export PATH=' + shlex.quote(str(target)) + ':"$PATH"')


if __name__ == '__main__':
    main()
