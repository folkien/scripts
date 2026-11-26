#!/usr/bin/env python3
"""Install Git and Bash Git aliases, preserving unrelated user settings."""
import argparse
import datetime
import os
from pathlib import Path
import shlex
import shutil
import subprocess


def git(*args):
    return subprocess.run(['git', *args], check=True, text=True, capture_output=True).stdout


def backup(path):
    if path.exists():
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        destination = path.with_name(path.name + '.scripts-backup-' + stamp)
        shutil.copy2(path, destination)
        print(f'Backup: {destination}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    aliases = root / '.gitconfig.aliases'
    shell_aliases = root / '.bashrc.git-aliases'
    home = Path.home()
    xdg = Path(os.environ.get('XDG_CONFIG_HOME', home / '.config')) / 'git/config'
    config = Path(os.environ.get('GIT_CONFIG_GLOBAL',
                  home / '.gitconfig' if (home / '.gitconfig').exists() or not xdg.exists() else xdg))
    bashrc = home / '.bashrc'
    git('config', '--file', str(aliases), '--list')
    subprocess.run(['bash', '-n', str(shell_aliases)], check=True)
    included = subprocess.run(['git', 'config', '--file', str(config), '--get-all', 'include.path'],
                              text=True, capture_output=True)
    if included.returncode not in (0, 1):
        parser.error(included.stderr.strip())
    add_include = str(aliases) not in included.stdout.splitlines()
    source = 'source ' + shlex.quote(str(shell_aliases))
    existing = bashrc.read_text() if bashrc.exists() else ''
    add_source = source not in existing.splitlines()
    print(f'Git aliases: {config}; Bash aliases: {bashrc}')
    if args.dry_run:
        print(f'Add Git include: {add_include}; add Bash source: {add_source}')
        return
    if add_include:
        backup(config)
        config.parent.mkdir(parents=True, exist_ok=True)
        git('config', '--file', str(config), '--add', 'include.path', str(aliases))
    if add_source:
        backup(bashrc)
        with bashrc.open('a') as output:
            output.write('\n# Git aliases from the scripts repository\n' + source + '\n')
    print('Installed Git aliases. Open a new terminal or run: ' + source)


if __name__ == '__main__':
    main()
