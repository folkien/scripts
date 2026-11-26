# scripts
Linux scripts and Ubuntu installers for diffrent things.

## Install Git aliases

```bash
bash install.sh --git-aliases
source ~/.bashrc
g st
```

This installs the Git aliases from `.gitconfig.aliases` and adds a source line
for `.bashrc.git-aliases` to `~/.bashrc`. Existing files are backed up before
changes. Repeating installation does not duplicate entries. Use `--dry-run`
to preview the destinations. Git identity and unrelated shell aliases are left
unchanged. Keep this repository in place because the configuration references it.

Examples: `g st` (status), `g co` (checkout), `g cm` / `g ci` (commit),
`g pl` (pull), `g pp` (push), `g graph` (history).
`git-rebase-last` uses the current branch's configured upstream;
`git branch-ancestor [base [tip]]` returns the merge base (upstream and HEAD
by default). `git-am-patch file.patch` accepts patch files directly.
`g sync` and `git-rebase-last` require the repository commands installed below.

Git alias installation is separate from command installation. An already open
terminal needs `source ~/.bashrc`; new Bash terminals load the aliases automatically.

Run the isolated Git integration test with:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

## Install commands only (Python 3)

Run from this repository:

```bash
bash install.sh --commands --dry-run
bash install.sh --commands
```

Installs the commands listed in `commands.tsv` into `~/.local/bin`, using this
checkout as their source. Keep the checkout in place. Existing unrelated commands
are never overwritten. No sudo, packages, services, Bash settings or Git settings
are changed. Use `--bin-dir /path/to/bin` to choose another destination.

This mode validates shell/Python syntax; individual commands may still require
external tools (for example ffmpeg, ImageMagick, Yakuake/qdbus or matplotlib).
Python commands use Python 3. Desktop, hardware and privileged operations depend
on the tools and permissions available on the machine.

The original installation modes (without `--commands`, including `all`) are
legacy workstation setup scripts and have not been migrated to Ubuntu 26.04.
