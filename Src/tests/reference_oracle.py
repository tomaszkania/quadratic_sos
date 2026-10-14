"""Independent bounded reference arithmetic used only by validation.

No production package is imported. Enumeration uses an unweighted trace box
from Tr(x^2) <= ceil(Tr(alpha) Tr(a) / N(a)), not the production weighted
row intervals. Representations are tested by explicit successive sumsets,
without Peters' criterion or a field-specific Pythagoras classification.
"""
from __future__ import annotations
from math import isqrt

Pair = tuple[int, int]
ZERO: Pair = (0, 0)


def multiply(D: int, x: Pair, y: Pair) -> Pair:
    """Multiply two pairs directly in the integral basis.

    Parameters
    ----------
    D : int
        Squarefree radicand.
    x, y : tuple[int, int]
        Integral coordinates.

    Returns
    -------
    tuple[int, int]
        Product coordinates.
    """
    m, n = x
    p, q = y
    if D % 4 == 1:
        return (m*p + ((D-1)//4)*n*q, m*q + n*p + n*q)
    return (m*p + D*n*q, m*q + n*p)


def trace(D: int, x: Pair) -> int:
    """Return the trace of an integral pair.

    Parameters
    ----------
    D : int
        Radicand.
    x : tuple[int, int]
        Integral pair.

    Returns
    -------
    int
        Field trace.
    """
    return 2*x[0] + (x[1] if D % 4 == 1 else 0)


def norm(D: int, x: Pair) -> int:
    """Return the norm directly in the integral basis.

    Parameters
    ----------
    D : int
        Radicand.
    x : tuple[int, int]
        Integral pair.

    Returns
    -------
    int
        Field norm.
    """
    m,n=x
    return m*m+m*n-((D-1)//4)*n*n if D%4==1 else m*m-D*n*n


def positive(D: int, x: Pair) -> bool:
    """Test strict positivity of both embeddings by trace and norm.

    Parameters
    ----------
    D : int
        Radicand.
    x : tuple[int, int]
        Integral pair.

    Returns
    -------
    bool
        Whether both embeddings are positive.
    """
    return trace(D,x)>0 and norm(D,x)>0


def below(D: int, x: Pair, y: Pair) -> bool:
    """Test the componentwise order independently of production code.

    Parameters
    ----------
    D : int
        Radicand.
    x, y : tuple[int, int]
        Integral pairs.

    Returns
    -------
    bool
        Whether x is at most y at both embeddings.
    """
    z=(y[0]-x[0],y[1]-x[1])
    return z==ZERO or positive(D,z)


def targets(D: int, B: int) -> list[Pair]:
    """Enumerate bounded positive targets from a deliberately coarse box.

    Parameters
    ----------
    D : int
        Radicand.
    B : int
        Non-negative trace bound.

    Returns
    -------
    list[tuple[int, int]]
        Positive targets of trace at most B.
    """
    return sorted(((m,n) for m in range(-B,B+1) for n in range(-B,B+1)
                   if 0<trace(D,(m,n))<=B and positive(D,(m,n))),
                  key=lambda x:(trace(D,x),x))


def weighted_values(D: int, a: Pair, alpha: Pair) -> dict[Pair, Pair]:
    """Enumerate admissible weighted squares using independent safe bounds.

    Parameters
    ----------
    D : int
        Radicand.
    a, alpha : tuple[int, int]
        Totally positive coefficient and target.

    Returns
    -------
    dict[tuple[int, int], tuple[int, int]]
        Nonzero values and a corresponding root.
    """
    # 1/min(sigma(a)) <= Tr(a)/N(a), so this bounds Tr(x^2).
    numerator=trace(D,alpha)*trace(D,a)
    denominator=norm(D,a)
    R=(numerator+denominator-1)//denominator
    if D%4==1:
        nmax=isqrt((2*R)//D)
        mmax=(isqrt(2*R)+nmax+1)//2
    else:
        nmax=isqrt(R//(2*D)); mmax=isqrt(R//2)
    result={}
    for m in range(-mmax,mmax+1):
        for n in range(-nmax,nmax+1):
            if (m,n)==ZERO:
                continue
            value=multiply(D,a,multiply(D,(m,n),(m,n)))
            if below(D,value,alpha):
                result.setdefault(value,(m,n))
    return result


def represented(D: int, coeffs: list[Pair], alpha: Pair) -> bool:
    """Decide fixed-rank representability by explicit clipped sumsets.

    Parameters
    ----------
    D : int
        Radicand.
    coeffs : list[tuple[int, int]]
        Positive diagonal coefficients.
    alpha : tuple[int, int]
        Positive target.

    Returns
    -------
    bool
        Whether a representation exists.
    """
    states={ZERO}
    for a in coeffs:
        values={ZERO,*weighted_values(D,a,alpha)}
        sums={(x[0]+s[0],x[1]+s[1]) for x in states for s in values}
        states={x for x in sums if below(D,x,alpha)}
    return alpha in states


def length(D: int, alpha: Pair) -> int | None:
    """Compute a bounded reference length without Peters or classification.

    Parameters
    ----------
    D : int
        Radicand.
    alpha : tuple[int, int]
        Positive target.

    Returns
    -------
    int or None
        Least length through five, or no representation through five.
    """
    values={ZERO,*weighted_values(D,(1,0),alpha)}
    states={ZERO}
    for r in range(1,6):
        sums={(x[0]+s[0],x[1]+s[1]) for x in states for s in values}
        states={x for x in sums if below(D,x,alpha)}
        if alpha in states:
            return r
    return None


def verify(D: int, coeffs: list[Pair], alpha: Pair, roots: list[Pair]) -> bool:
    """Substitute integral roots using only the reference arithmetic.

    Parameters
    ----------
    D : int
        Radicand.
    coeffs : list[tuple[int, int]]
        Coefficients.
    alpha : tuple[int, int]
        Claimed target.
    roots : list[tuple[int, int]]
        Roots.

    Returns
    -------
    bool
        Whether the claimed identity holds.
    """
    if len(coeffs)!=len(roots):
        return False
    total=ZERO
    for a,x in zip(coeffs,roots):
        y=multiply(D,a,multiply(D,x,x))
        total=(total[0]+y[0],total[1]+y[1])
    return total==alpha
