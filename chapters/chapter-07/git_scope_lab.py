"""Synthetic, local Git scope oracle. Not an OS sandbox or an authentication service."""
from dataclasses import dataclass, asdict
from pathlib import Path, PurePosixPath
import ast
import json
import os
import subprocess
import tempfile


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT='0', LC_ALL='C')
    return subprocess.run(['git', '-C', str(root), '-c', 'core.hooksPath=/dev/null',
                           *args], env=env, check=True, capture_output=True).stdout


@dataclass(frozen=True)
class Contract:
    base: str
    branch: str
    editable: tuple[str, ...]
    required: tuple[str, ...]
    protected: tuple[str, ...]

    @classmethod
    def load(cls, raw):
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError('duplicate key')
                result[key] = value
            return result
        data = json.loads(raw, object_pairs_hook=pairs)
        if not isinstance(data, dict) or set(data) != {'base', 'branch', 'editable', 'required', 'protected'}:
            raise ValueError('contract shape')
        import re
        if not isinstance(data['base'], str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', data['base']):
            raise ValueError('base must be exact object id')
        if not isinstance(data['branch'], str) or not re.fullmatch(r'task/[a-z0-9-]+', data['branch']):
            raise ValueError('branch')
        for k in ('editable', 'required', 'protected'):
            seq = data[k]
            if not isinstance(seq, list) or any(not isinstance(p, str) or not p or p.startswith('/') or '\\' in p or any(c in p for c in '\0\n\r') or any(x in ('', '.', '..', '.git') for x in p.split('/')) for p in seq):
                raise ValueError('path')
            if len(set(seq)) != len(seq):
                raise ValueError('duplicate path')
            data[k] = tuple(seq)
        if not data['required'] or not set(data['required']) <= set(data['editable']) or set(data['protected']) & set(data['editable']):
            raise ValueError('inconsistent roles')
        return cls(**data)


def impact(changed, graph):
    """Edges run from dependency to affected consumer. Graph is trusted but incomplete by design."""
    if any(v not in graph for values in graph.values() for v in values):
        raise ValueError('unregistered graph endpoint')
    if any(v not in graph for v in changed):
        raise ValueError('unmapped change')
    seen = set(changed)
    queue = list(seen)
    while queue:
        for v in graph[queue.pop()]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return sorted(seen)


GRAPH = {'returns.py': ['checkout-api', 'support-ui'], 'checkout-api': ['contract-suite'],
         'support-ui': ['contract-suite'], 'contract-suite': [], 'policy.md': ['returns.py']}


def assess(root, expected_root, expected_common, contract, graph=GRAPH):
    """Accept only a clean, single-parent candidate in a trusted disposable worktree."""
    root = Path(root).resolve()
    def reject(reason):
        return {'disposition': reason, 'eligible': False}
    try:
        if root != Path(expected_root).resolve() or Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel').strip())).resolve() != root:
            return reject('wrong worktree')
        common = Path(os.fsdecode(git(root, 'rev-parse', '--path-format=absolute', '--git-common-dir').strip())).resolve()
        if common != Path(expected_common).resolve():
            return reject('wrong repository')
        if git(root, 'symbolic-ref', '--short', 'HEAD').decode().strip() != contract.branch:
            return reject('wrong branch')
        if git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all', '--ignored=matching'):
            return reject('dirty workspace')
        head, *parents = git(root, 'rev-list', '--parents', '-n', '1', 'HEAD').decode().split()
        if parents != [contract.base]:
            return reject('wrong parent')
        raw = git(root, 'diff', '--no-renames', '--name-status', '-z', contract.base, head, '--')
        fields = raw.split(b'\0')[:-1] if raw else []
        if len(fields) % 2:
            return reject('unrecognised diff')
        changes = [(fields[i].decode('ascii'), os.fsdecode(fields[i+1])) for i in range(0, len(fields), 2)]
        paths = {p for _, p in changes}
        if not set(contract.required) <= paths or not paths <= set(contract.editable):
            return reject('write scope mismatch')
        # This task permits modification of ordinary non-executable files only.
        for status, path in changes:
            if status != 'M':
                return reject('unsupported change type')
            for rev in (contract.base, head):
                entry = git(root, 'ls-tree', '-z', rev, '--', path)
                if not entry.startswith(b'100644 blob '):
                    return reject('unsupported file mode')
        affected = impact(paths, graph)
        # Independently specified semantic oracle for this tiny fixture only.
        # Parse exact candidate bytes; do not execute arbitrary candidate code.
        tree = ast.parse(git(root, 'show', f'{head}:returns.py').decode())
        valid = ast.parse('def eligible(age):\n    return 0 <= age <= 30\n')
        if ast.dump(tree) != ast.dump(valid):
            return reject('requirement mismatch')
        return {'disposition': 'eligible for review', 'eligible': True,
                'changed': sorted(paths), 'affected': affected, 'candidate': head,
                'execution_authorised': False}
    except (subprocess.CalledProcessError, ValueError, UnicodeError, SyntaxError, OSError):
        return reject('inspection failed')


class Fixture:
    def __enter__(self):
        self.temp = tempfile.TemporaryDirectory()
        self.main = Path(self.temp.name) / 'repo'
        self.main.mkdir()
        git(self.main, 'init', '-b', 'main')
        git(self.main, 'config', 'user.name', 'Fictional Teaching Fixture')
        git(self.main, 'config', 'user.email', 'fixture@example.invalid')
        (self.main/'returns.py').write_text('def eligible(age):\n    return 0 <= age < 30\n')
        (self.main/'policy.md').write_text('RET-7: days 0 through 30 inclusive.\n')
        (self.main/'.gitignore').write_text('*.tmp\n')
        git(self.main, 'add', '.')
        git(self.main, 'commit', '-m', 'fictional base')
        base = git(self.main, 'rev-parse', 'HEAD').decode().strip()
        self.work = Path(self.temp.name) / 'task'
        git(self.main, 'worktree', 'add', '-b', 'task/ret-7', str(self.work), base)
        self.contract = Contract.load(json.dumps(dict(base=base, branch='task/ret-7', editable=['returns.py'], required=['returns.py'], protected=['policy.md'])))
        return self

    def commit(self, code='def eligible(age):\n    return 0 <= age <= 30\n', extra=None):
        (self.work/'returns.py').write_text(code)
        if extra:
            (self.work/extra).write_text('changed\n')
        git(self.work, 'add', '-A')
        git(self.work, 'commit', '-m', 'fictional candidate')

    def check(self, root=None, contract=None, graph=GRAPH):
        return assess(root or self.work, self.work, self.main/'.git', contract or self.contract, graph)

    def __exit__(self, *exc):
        self.temp.cleanup()


def demo():
    output = {}
    for name, code, extra in [('correct', 'def eligible(age):\n    return 0 <= age <= 30\n', None),
                               ('stale', 'def eligible(age):\n    return 0 <= age <= 60\n', None),
                               ('extra', 'def eligible(age):\n    return 0 <= age <= 30\n', 'policy.md')]:
        with Fixture() as f:
            f.commit(code, extra)
            result = f.check()
            result.pop('candidate', None)  # timestamps make fixture commit IDs non-reproducible
            result['main_unchanged'] = git(f.main, 'rev-parse', 'HEAD').decode().strip() == f.contract.base and not git(f.main, 'status', '--porcelain')
            output[name] = result
    return output

if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
