import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GitAliasesTest(unittest.TestCase):
    def test_install_and_use(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'),
                       GIT_CONFIG_GLOBAL=str(home / '.gitconfig'), GIT_CONFIG_NOSYSTEM='1',
                       GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.com',
                       GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.com',
                       GIT_SEQUENCE_EDITOR='true')

            def run(*args, check=True):
                return subprocess.run(args, cwd=home, env=env, text=True,
                                      capture_output=True, check=check)

            (home / '.bashrc').write_text('# existing settings\n')
            run('git', 'config', '--global', 'user.name', 'Keep Me')
            install = ('bash', str(ROOT / 'install.sh'), '--git-aliases')
            run(*install)
            before = [(home / name).read_text() for name in ('.bashrc', '.gitconfig')]
            run(*install)
            self.assertEqual(before, [(home / name).read_text() for name in ('.bashrc', '.gitconfig')])
            self.assertEqual(run('git', 'config', '--global', 'user.name').stdout.strip(), 'Keep Me')
            self.assertEqual(run('git', 'config', 'alias.pl').stdout.strip(), 'pull')
            run('git', 'init', '-b', 'main')
            run('git', 'commit', '--allow-empty', '-m', 'initial')
            run('git', 'commit', '--allow-empty', '-m', 'next')
            status = run('bash', '--noprofile', '--norc', '-ic', 'source ~/.bashrc\ng st --porcelain').stdout
            self.assertEqual(status, run('git', 'status', '--porcelain').stdout)
            self.assertEqual(run('git', 'branch-ancestor', 'HEAD~1', 'HEAD').stdout,
                             run('git', 'rev-parse', 'HEAD~1').stdout)
            self.assertEqual(run('bash', str(ROOT / 'git-edit.sh'), check=False).returncode, 2)
            file = home / 'tracked'
            file.write_text('original\n')
            run('git', 'add', 'tracked')
            run('git', 'commit', '-m', 'tracked file')
            file.write_text('local changes\n')
            run('git', 'add', 'tracked')
            run('bash', str(ROOT / 'git-edit.sh'), '1')
            self.assertEqual(file.read_text(), 'local changes\n')
            self.assertEqual(run('git', 'stash', 'list').stdout, '')
            self.assertTrue(list(home.glob('.bashrc.scripts-backup-*')))
            self.assertTrue(list(home.glob('.gitconfig.scripts-backup-*')))


if __name__ == '__main__':
    unittest.main()
