"""Audit the archived encoding against pinned BBM sources. No SAT solver."""
import itertools, json

def parse(p):
    rules = {}
    deps = {}
    for line in p.read_text().splitlines()[1:]:
        if not line.strip():
            continue
        x, e = map(str.strip, line.split(',', 1))
        if not x.isidentifier() or x in rules:
            raise ValueError(x)
        import re
        prec = {'(': 0, '|': 1, '&': 2, '!': 3}
        ops = []
        rules[x] = []
        deps[x] = set()
        for t in re.findall('\\w+|[^\\s]', e or x):
            if t in ('(', '!'):
                ops.append(t)
            elif t == ')':
                while ops[-1] != '(':
                    rules[x].append(ops.pop())
                ops.pop()
            elif t in ('|', '&'):
                while ops and prec[ops[-1]] >= prec[t]:
                    rules[x].append(ops.pop())
                ops.append(t)
            else:
                rules[x].append(t)
                if t not in ('0', '1'):
                    deps[x].add(t)
        if '(' in ops:
            raise ValueError(x)
        rules[x].extend(reversed(ops))
    for x in sorted(set().union(*deps.values()) - rules.keys()):
        rules[x] = [x]
        deps[x] = {x}
    return (rules, deps)

def check(cond, msg):
    if not cond:
        raise ValueError(msg)

def rebuild(models, root):
    rules = {}
    deps = {}
    for i, p in models.items():
        rules[i], deps[i] = parse(p)

    def inputs(i):
        return {x for x, a in rules[i].items() if a == [x]}
    free = inputs('268')
    check(free == inputs('269') and len(free) == 47, 'input mismatch')

    def internal(i):
        return set(rules[i]) - free & set().union(*deps[i].values())
    cand = sorted((x for x in internal('268') & internal('269') if not x.startswith(('v_Proliferation', 'v_Apoptosis', 'v_EMT', 'v_Inflammation'))))

    def bits(name):
        return ['v_' + name + s for s in ('', '_b2', '_b3', '_b4', '_b5')]
    P, A = (bits('Proliferation'), bits('Apoptosis'))

    def expr(tokens, env, neg, gate):
        stack = []
        for t in tokens:
            if t == '!':
                stack[-1] = neg(stack[-1])
            elif t in ('&', '|'):
                y = stack.pop()
                stack[-1] = gate(t, stack[-1], y)
            else:
                stack.append(env[t])
        result, = stack
        return result

    class CNF:

        def __init__(self):
            self.cs = []
            self.n = 0
            self.worlds = []
            self.sels = []
            self.memo = {}
            self.one = self.new()
            self.add(self.one)
            self.inputs = {k: self.new() for k in sorted(free)}

        def new(self):
            self.n += 1
            return self.n

        def add(self, *c):
            self.cs.append(c)

        def gate(self, op, a, b):
            k = (op, a, b)
            if k in self.memo:
                return self.memo[k]
            z = self.new()
            self.memo[k] = z
            if op == '&':
                self.add(-z, a)
                self.add(-z, b)
                self.add(z, -a, -b)
            else:
                self.add(z, -a)
                self.add(z, -b)
                self.add(-z, a, b)
            return z

        def select(self):
            for _ in range(2):
                r = {x: self.new() for x in cand}
                self.sels.append(r)
                self.add(*r.values())
                for a, b in itertools.combinations(r.values(), 2):
                    self.add(-a, -b)
            for x in cand:
                for y in cand:
                    if x >= y:
                        self.add(-self.sels[0][x], -self.sels[1][y])

        def world(self, i, which=(), fixed=(), bad=True):
            v = dict(self.inputs)
            for k in rules[i]:
                if k not in free:
                    v[k] = self.new()
            self.worlds.append((i, which, fixed, bad, v))
            env = dict(v)
            env.update({'1': self.one, '0': -self.one})
            for k, t in rules[i].items():
                if k in free:
                    continue
                if k in fixed:
                    self.add(-v[k])
                    continue
                a = expr(t, env, lambda z: -z, self.gate)
                guards = [self.sels[j][k] for j in which if k in self.sels[j]]
                for g in guards:
                    self.add(-g, -v[k])
                self.add(*guards, -v[k], a)
                self.add(*guards, v[k], -a)
            for tr in itertools.combinations(P, 3):
                self.add(*(v[k] if bad else -v[k] for k in tr))
            if bad:
                for k in A:
                    self.add(-v[k])

        def write(self, p):
            with p.open('w') as f:
                print('p cnf', self.n, len(self.cs), file=f)
                for row in self.cs:
                    print(*row, 0, file=f)
            p.with_suffix('.map.json').write_text(json.dumps(dict(inputs=self.inputs, selectors=self.sels, worlds=self.worlds), indent=1))

        def verify(self, s):
            check(len(s) == self.n and set(s) <= set('01'), 'bad bits')
            val = lambda a: (s[abs(a) - 1] == '1') == (a > 0)
            check(all((any(map(val, c)) for c in self.cs)), 'CNF mismatch')
            pair = [next((k for k, a in r.items() if val(a))) for r in self.sels]
            for i, which, fixed, bad, v in self.worlds:
                off = set(fixed) | {pair[j] for j in which}
                env = {k: val(a) for k, a in v.items()}
                env.update({'0': False, '1': True})
                for k, t in rules[i].items():
                    z = False if k in off else expr(t, env, lambda a: not a, lambda op, a, b: a and b if op == '&' else a or b)
                    check(z == env[k], 'BNET mismatch ' + k)
                check((sum((env[x] for x in P)) >= 3) == bad and (not bad or not any((env[x] for x in A))), 'output mismatch')
            return pair

    def propose():
        c = CNF()
        c.select()
        for i in rules:
            for which in [(), (0,), (1,), (0, 1)]:
                c.world(i, which, bad=len(which) < 2)
        return c

    def challenge(i, pair):
        c = CNF()
        c.world(i, fixed=pair)
        return c
    pair = ['v_BRAF_P', 'v_MTORC1_P']
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        for key in ['proposal', '268', '269']:
            c = propose() if key == 'proposal' else challenge(key, pair)
            path = Path(tmp) / 'problem.cnf'
            c.write(path)
            check(json.loads(path.with_suffix('.map.json').read_text()) == json.loads((root / key / 'problem.map.json').read_text()), 'map mismatch')
            data = (root / key / 'problem.cnf').read_text().splitlines()[1:]
            expected = path.read_text().splitlines()[1:]
            check(data[:len(expected)] == expected, 'formula mismatch')
            if key == 'proposal':
                check(c.verify((root / key / 'model.bits').read_text().strip()) == pair, 'pair mismatch')
                allowed = {f'-{a} -{b} 0' for x, a in c.sels[0].items() for y, b in c.sels[1].items() if x < y}
                extra = data[len(expected):]
                check(len(extra) == len(set(extra)) == 1022 and set(extra) <= allowed, 'unexpected exclusions')
            else:
                check(data == expected, 'extra clauses')
            print(key, 'source and encoding verified')
