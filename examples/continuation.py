"""Finite checks for Mathematics of Relational Organisation.

Recompute the gap on the full state in core A, core B, shell A, shell B
order. The shell tests below never condition a native act on an outcome.
The pattern example uses the two tables in data/pairing.csv.
"""
import csv
from math import acos, atanh, cos, log, pi, sin, sqrt, tanh
from pathlib import Path

import numpy as np

rng = np.random.default_rng(152026)
I = np.eye(4)
S = I[[0, 2, 1, 3]]
V = S.copy()
G = np.kron(V, S)
b, u, v, c = I
a, d = (u + v) / sqrt(2), (u - v) / sqrt(2)
core = [np.outer(x, x) for x in (a, d)]
signs = (1, -1)
X, Z = np.outer(a, d) + np.outer(d, a), core[0] - core[1]
J = core[0] + core[1]


def check(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=3e-12, rtol=3e-12)


def proj(x):
    return np.outer(x, x.conj())


def pair_marginal(rho, keep):
    axes = list(keep) + [j for j in range(4) if j not in keep]
    axes += [j + 4 for j in axes]
    return rho.reshape((2,) * 8).transpose(axes).reshape(4, 4, 4, 4).trace(axis1=1, axis2=3)


def record(rho):
    """Unnormalised shell states of the two core parities."""
    return tuple(pair_marginal(np.kron((I + e * V) / 2, I) @ rho, (2, 3))
                 for e in signs)


def realise(blocks):
    return sum(np.kron(p, x) for p, x in zip(core, blocks))


def mean(h, observable):
    return float(np.trace(h @ observable).real)


def gap(s):
    return 2 * atanh(s)


def native(h, t, generator=G):
    s = mean(h, generator)
    if abs(s) >= 1 - 1e-14:
        return h  # Stationary sharp inputs, allowing for roundoff in this test.
    angle = t * gap(s) / 2
    w = cos(angle) * np.eye(len(h)) + 1j * sin(angle) * generator
    return w @ h @ w.conj().T


def compressed(blocks, t):
    s = mean(blocks[0] - blocks[1], S)
    if abs(s) >= 1 - 1e-14:
        return blocks
    angle = t * gap(s) / 2
    w = cos(angle) * I + 1j * sin(angle) * S
    return w @ blocks[0] @ w.conj().T, w.conj().T @ blocks[1] @ w


def rotate(h, w):
    unitary = np.kron(I, w)
    return unitary @ h @ unitary.conj().T


def prepare(h, A, z=0.5):
    """Apply the deterministic measure-and-prepare map to the shells."""
    out = np.zeros_like(h, dtype=complex)
    for e in signs:
        effect = (I + e * A) / 2
        env = pair_marginal(np.kron(I, effect) @ h, (0, 1))
        out += np.kron(env, (J + sqrt(1 - z*z) * X + e*z*Z) / 2)
    return out


def prob(h):
    return (1 + mean(h, np.kron(I, X))) / 2


def square(h, A):
    p = prob(native(prepare(h, A), 1))
    angle = acos(np.clip((2*p - 1) / (sqrt(3)/2), -1, 1))
    return (2*tanh(angle/2))**2


def witness():
    psi, perpendicular = (sqrt(3)*a + 1j*d)/2, (a - 1j*sqrt(3)*d)/2
    chi, chi2 = (b + c)/sqrt(2), (b - c)/sqrt(2)
    w = (np.outer((a + 1j*d)/sqrt(2), b) + np.outer((a - 1j*d)/sqrt(2), c)
         + np.outer(chi, psi.conj()) + np.outer(chi2, perpendicular.conj()))
    check(w @ w.conj().T, I)
    first, second = [realise((proj(psi)/2 + proj(k)/4, proj(l)/4))
                     for k, l in [(b, c), (c, b)]]
    read = np.kron(I, np.diag([1, 1, 0, 0]))
    read00, read01 = np.kron(I, proj(b)), np.kron(I, proj(u))
    check(np.linalg.eigvalsh(first), np.linalg.eigvalsh(second))
    for t in np.linspace(-3, 15, 61):
        left, right = [native(h, t) for h in (first, second)]
        for state in (left, right):
            check(mean(state, read00), 0.25)
            check(mean(state, read01), 0.25 + sqrt(3)*sin(t*gap(0.25))/8)
            check(mean(state, read), mean(state, read00) + mean(state, read01))
        for keep in ((0, 1), (2, 3), (0, 2), (1, 3)):
            check(pair_marginal(left, keep), pair_marginal(right, keep))
    shell = lambda h: pair_marginal(h, (2, 3))
    if np.linalg.norm(shell(native(first, 1)) - shell(first)) < 0.01:
        raise ValueError("The common trajectory should move")
    check(shell(rotate(first, w)), shell(rotate(second, w)))
    after = rotate(first, w)
    fresh = np.kron(pair_marginal(after, (0, 1)), shell(after))
    for t in np.linspace(0, 2*pi/gap(0.5), 65):
        check(mean(native(fresh, t), read), 0.5)
        states = [native(rotate(h, w), t) for h in (first, second)]
        for keep in ((0, 2), (1, 3)):
            eig = [np.linalg.eigvalsh(pair_marginal(h, keep)) for h in states]
            check(*eig)
    for h, e in zip((first, second), signs):
        rotated = rotate(h, w)
        check(mean(h, G), 0.25)
        check(mean(rotated, G), 0.5)
        for t in np.linspace(0, 2*pi/gap(0.5), 65):
            check(mean(native(rotated, t), read), 0.5 + e*sin(t*gap(0.5))/4)
        end = mean(native(rotated, pi/(2*gap(0.5))), read)
        print(f"Branch {e:+d}   first-shell probability {end:.6f}")
        A, B = proj(psi), proj(b) - proj(c)
        check([square(h, x) for x in (A, B, (A+B)/2, (A-B)/2)],
              [0.25, 0.25, (1+e)/8, (1-e)/8])
    # A memory can be entangled with the shells inside a single parity.
    entangled = proj((np.kron(b, a) + np.kron(c, d))/sqrt(2))
    fresh = np.kron(pair_marginal(entangled, (0, 1)), shell(entangled))
    check(record(entangled), record(fresh))
    check(np.trace(fresh @ fresh), 0.25)
    for sharp in (np.kron(b, a), np.kron(d, a)):
        h = proj(sharp)
        check(record(native(h, 1)), compressed(record(h), 1))
    print("Common moving trajectory, signed response, invisible replacement and endpoints checked.")


def random_matrix(n):
    return rng.normal(size=(n, n)) + 1j*rng.normal(size=(n, n))


def contraction():
    m = random_matrix(4)
    return (m + m.conj().T) / np.linalg.norm(m + m.conj().T, 2)


def basis(k):
    """Hermitian contractions on the first k shell coordinates."""
    result = [proj(x) for x in I[:k]]
    for j in range(k):
        for i in range(j):
            entry = np.outer(I[i], I[j])
            result.extend((entry + entry.T, 1j*(entry - entry.T)))
    return result


def check_settings():
    for k in range(1, 5):
        sig = np.diag([1/k]*k + [0]*(4-k))
        tests = basis(k)
        n = k*k
        check(len(tests), n)
        # Include a zero record and examples with a delayed or a negative pivot.
        for pivot in [None, 0, n//2, n-1]:
            D = np.zeros_like(sig, dtype=complex)
            if pivot is not None:
                D = -0.14*tests[pivot] + 0.04*tests[-1]
            blocks = [(sig + e*D)/2 for e in signs]
            if min(np.linalg.eigvalsh(blocks).ravel()) < -1e-14:
                raise ValueError("Infeasible test record")
            h = realise(blocks)
            coeff = np.array([mean(D, test) for test in tests])
            observed = []
            anchor = None
            for test in tests:
                if anchor is None:
                    sq = square(h, test)
                    # The proof uses exact zero. This tolerance is for these inputs only.
                    value = 0 if sq < 1e-13 else sqrt(sq)
                    if value:
                        anchor, u0 = test, value
                else:
                    query = (anchor + u0*test/2)/(1 + u0/2)
                    value = 2*((1 + u0/2)*sqrt(square(h, query)) - u0)/u0
                observed.append(value)
            check(np.outer(observed, observed), np.outer(coeff, coeff))
            # Interpolate the squared polynomial in a stable orthogonal basis.
            # The physical controls below still use the monomials of the proof.
            points = (1 + np.polynomial.chebyshev.chebpts1(2*n-1))/2
            squares = []
            for x in points:
                control = sum(x**j * B for j, B in enumerate(tests))/n
                squares.append(square(h, control))
            polynomial = np.polynomial.Chebyshev.fit(points, squares, 2*n-2,
                                                     domain=[0, 1])
            xs = np.linspace(0, 1, 51)
            check(polynomial(xs), (np.polynomial.polynomial.polyval(xs, coeff)/n)**2)
        print(f"Rank {k}   {2*n-1} fixed and {n} adaptive settings checked")


def distance(hermitian):
    return sum(abs(np.linalg.eigvalsh(hermitian)))/2


def repeat():
    # Product launches with mixed cores, a parity-sharp core, and a balanced core.
    rng2 = np.random.default_rng(42)
    q = rng2.normal(size=(4, 4)) + 1j*rng2.normal(size=(4, 4))
    gamma = q @ q.conj().T
    gamma /= np.trace(gamma)
    Bp, Bm = (I + S)/2, (I - S)/2
    sig = 0.8*proj((sqrt(3)*a + 1j*d)/2) + 0.2*I/4
    size = np.linalg.norm(Bp @ sig @ Bm, ord="nuc")
    for core_state in [gamma, proj(a), proj(d), I/4, proj(u)]:
        r = mean(core_state, V)
        start = np.kron(core_state, sig)
        for t in (0, 0.23, 1.0, 3.7, pi/gap(mean(start, G)) if r else 2):
            root = native(start, t)
            phase = t*gap(mean(start, G))
            pos, neg = record(root)
            residual = pos - neg - r*(pos+neg)
            eps = distance(residual)
            check(eps, (1-r*r)*abs(sin(phase))*size)
            fresh = np.kron(core_state, pos+neg)
            delta = pair_marginal(native(root, t) - native(fresh, t), (2, 3))
            check(distance(delta), eps*abs(sin(phase)))
    # Figure 6. The same independent launch gives different verdicts at two breaks.
    gamma = 0.75*core[0] + 0.25*core[1]
    start = np.kron(gamma, proj((sqrt(3)*a + 1j*d)/2))
    for phase, expected in [(pi, 0), (3*pi/2, 3*sqrt(3)/16)]:
        t = phase/gap(mean(start, G))
        mid = native(start, t)
        fresh = np.kron(gamma, pair_marginal(mid, (2, 3)))
        delta = pair_marginal(native(mid, t) - native(fresh, t), (2, 3))
        check(distance(delta), expected)
    correlated = realise((proj(b)/2, proj(c)/2))
    fresh = np.kron((core[0]+core[1])/2, (proj(b)+proj(c))/2)
    for h in (correlated, fresh):
        check(native(h, 2.6), h)
    check([square(h, proj(b)-proj(c)) for h in (correlated, fresh)], [1, 0])
    print("Equal-repeat identity and correlated-launch counterexample checked.")


def trials(count=40):
    check(S @ J, Z)
    for _ in range(count):
        m = random_matrix(16)
        h = m @ m.conj().T
        h /= np.trace(h)
        R = record(h)
        sig, D = sum(R), R[0] - R[1]
        A, B = contraction(), contraction()
        x, y = mean(D, A), mean(D, B)
        check(mean(prepare(h, A), G), x/2)
        ra, rb, rab = square(h, A), square(h, B), square(h, (A+B)/2)
        check([ra, rb], [x*x, y*y])
        check(4*rab - ra - rb, 2*x*y)
        check(square(h, (A-B)/2), (ra+rb)/2 - rab)
        # A centred reading compared with a fresh, independent core.
        residual = D - np.trace(D).real * sig
        vals, vecs = np.linalg.eigh(residual)
        sign = (vecs * np.sign(vals)) @ vecs.conj().T
        A0 = (sign - mean(sig, sign)*I)/2
        eps = sum(abs(vals))/2
        check(mean(D, A0), eps)
        reset = np.kron(pair_marginal(h, (0, 1)), sig)
        for z in (0.8, 0.35, 0.1):
            t = pi/gap(z*eps)
            diff = prob(native(prepare(reset, A0, z), t)) - prob(native(prepare(h, A0, z), t))
            check(diff, sqrt(1 - z*z))
        # The two comparison states carry opposite parity labels.
        other = realise(R[::-1])
        for _ in range(6):
            w, _ = np.linalg.qr(random_matrix(4))
            h, other = rotate(h, w), rotate(other, w)
            R = tuple(w @ x @ w.conj().T for x in R)
            t = rng.uniform(-3, 3)
            h, other, R = native(h, t), native(other, t), compressed(R, t)
            check(record(h), R)
            check(record(other), R[::-1])
            check(pair_marginal(h, (2, 3)), pair_marginal(other, (2, 3)))
        check(record(prepare(h, A)), record(prepare(other, A))[::-1])
    print(f"{count} seeded trials checked for parity updates, sign, held-out forecasts and reset contrast.")


def preparation_checks():
    """Separate constraints on marginals, sign associations and joint states."""
    def contrast(x):
        return np.diag([(1+x)/2, (1-x)/2])

    # Chapter 4. The two preparations have the same separate shell states.
    marked = contrast(0.5)
    product = np.kron(contrast(0), marked)
    correlated = np.diag([0.5, 0, 0.25, 0.25])
    pair = correlated.reshape(2, 2, 2, 2)
    check(pair.trace(axis1=1, axis2=3), contrast(0))
    check(pair.trace(axis1=0, axis2=2), marked)
    check([mean(h, S) for h in (product, correlated)], [0.5, 0.75])

    # Chapter 12. Equal Schmidt weights give a blank on the support.
    for k in (2, 3):
        vector = (np.eye(k*k)[0] + np.eye(k*k)[k+1])/sqrt(2)
        local = proj(vector).reshape(k, k, k, k).trace(axis1=1, axis2=3)
        check(distance(local - np.eye(k)/k), 1 - 2/k)
        check(np.linalg.matrix_rank(np.kron(local, local)), 4)

    # Chapter 15. A coherence between FH and HF leaves all nine counts fixed.
    swap3 = np.eye(9).reshape(3, 3, 3, 3).swapaxes(0, 1).reshape(9, 9)
    weights = np.zeros((2, 3, 3))
    with (Path(__file__).resolve().parents[1]/"data"/"pairing.csv").open() as f:
        for row in csv.DictReader(f):
            i, j = ("FHT".index(row[key]) for key in ("row", "column"))
            weights[int(row["table"])-1, i, j] = int(row["weight_out_of_48"])/48
    states = [np.diag(w.ravel()) for w in weights]
    check([mean(h, swap3) for h in states], [0.5, 0.75])
    coherent = states[0].copy()
    coherent[1, 3] = coherent[3, 1] = 0.02
    assert np.linalg.eigvalsh(coherent).min() >= 0
    check(coherent.diagonal(), states[0].diagonal())
    check(mean(coherent, swap3), 0.54)

    # Chapter 16. Even the joint shell state and the interior state can agree.
    gamma = 0.75*core[0] + 0.25*core[1]
    independent = np.kron(gamma, product)
    associated = realise([0.75*np.kron(contrast(1/3), marked),
                          0.25*np.kron(contrast(-1), marked)])
    check(pair_marginal(associated, (0, 1)), gamma)
    check(pair_marginal(associated, (2, 3)), product)
    scalar = np.kron(gamma, np.kron(np.eye(3)/3, np.diag([2/3, 1/6, 1/6])))
    binary_test = np.kron(np.eye(8), np.diag([1, -1]))
    scalar_test = np.kron(np.eye(12), np.diag([1, -0.5, -0.5]))
    for state, generator, test, k, rate, inferred in [
            (independent, G, binary_test, 2, log(5/3), 0.5),
            (associated, G, binary_test, 2, log(11/5), 0.75),
            (scalar, np.kron(V, swap3), scalar_test, 3, log(7/5), 0.5)]:
        check(gap(mean(state, generator)), rate)
        check(k*tanh(rate/2), inferred)
        for t in (0, 1, pi/(2*rate), pi/rate):
            check(mean(native(state, t, generator), test), 0.5*cos(rate*t/2)**2)
    print("Blank partners, Schmidt support, pattern coherences and cross-instrument rates checked.")


if __name__ == "__main__":
    witness()
    check_settings()
    repeat()
    trials()
    preparation_checks()
