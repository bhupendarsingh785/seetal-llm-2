#!/usr/bin/env python3
"""mathx.py — ganit ke 126 sutra: quadratic, geometry, sequences, probability, compound interest, vectors, matrices, prime approx. Har sutra chalne wala function hai (prose nahi).

Arjun: *"math ke formule aur pura math samajh rahe ho jaruri hai har chij
calculation ke liye."*

`physics.py` aur `chemistry.py` ke saath ek hi pattern.

Use:
  python3 mathx.py list
  python3 mathx.py run quadratic_root_plus a=1 b=-3 c=2
  python3 mathx.py selftest

## Simple bhasha

Har formula ke saath ek line: **kya hai, kyun**.
"""
import math

F_ = {}

def reg(unit, desc, params):
    def deco(fn):
        F_[fn.__name__] = (fn, unit, desc, params)
        return fn
    return deco


# ══════════════ 1. ALGEBRA ══════════════
# "Quadratic" = x^2 wala equation. Do jawab hote hain.

@reg("", "quadratic root 1: x = (-b + sqrt(b^2-4ac)) / 2a", ["a", "b", "c"])
def quadratic_root_plus(a, b, c):
    return (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)

@reg("", "quadratic root 2: x = (-b - sqrt(b^2-4ac)) / 2a", ["a", "b", "c"])
def quadratic_root_minus(a, b, c):
    return (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)

@reg("", "discriminant: D = b^2 - 4ac  (>0 do root, =0 ek, <0 koi nahi)", ["a", "b", "c"])
def discriminant(a, b, c): return b * b - 4 * a * c

@reg("", "sum of roots = -b/a", ["a", "b"])
def sum_roots(a, b): return -b / a

@reg("", "product of roots = c/a", ["a", "c"])
def product_roots(a, c): return c / a

@reg("", "log: log(ab) = log a + log b", ["a", "b"])
def log_product(a, b): return math.log(a) + math.log(b)

@reg("", "log: log(a/b) = log a - log b", ["a", "b"])
def log_quotient(a, b): return math.log(a) - math.log(b)

@reg("", "log: log(a^n) = n log a", ["a", "n"])
def log_power(a, n): return n * math.log(a)

@reg("", "log base change: log_b(a) = ln(a)/ln(b)", ["a", "b"])
def log_base(a, b): return math.log(a) / math.log(b)

@reg("", "compound interest: A = P(1 + r/n)^(nt)", ["P", "r", "n", "t"])
def compound_interest(P, r, n, t): return P * (1 + r / n) ** (n * t)

@reg("", "simple interest: I = P x r x t", ["P", "r", "t"])
def simple_interest(P, r, t): return P * r * t

@reg("", "percentage change = (new - old) / old x 100", ["old", "new"])
def percent_change(old, new): return ((new - old) / old) * 100.0


# ══════════════ 2. GEOMETRY ══════════════
# "Area" = kitni jagah. "Perimeter" = chaaro taraf ki lambai.

@reg("m2", "triangle area (base x height / 2)", ["base", "height"])
def area_triangle(base, height): return 0.5 * base * height

@reg("m2", "triangle area (Heron: teen bhuja se)", ["a", "b", "c"])
def area_triangle_heron(a, b, c):
    s = (a + b + c) / 2
    return math.sqrt(max(0, s * (s - a) * (s - b) * (s - c)))

@reg("m2", "circle area = pi r^2", ["r"])
def area_circle(r): return math.pi * r * r

@reg("m", "circumference = 2 pi r", ["r"])
def circumference(r): return 2 * math.pi * r

@reg("m2", "trapezoid area = (a+b)/2 x h", ["a", "b", "h"])
def area_trapezoid(a, b, h): return ((a + b) / 2) * h

@reg("m2", "parallelogram area = base x height", ["base", "height"])
def area_parallelogram(base, height): return base * height

@reg("m3", "cylinder volume = pi r^2 h", ["r", "h"])
def volume_cylinder(r, h): return math.pi * r * r * h

@reg("m2", "cylinder surface = 2 pi r (r + h)", ["r", "h"])
def surface_cylinder(r, h): return 2 * math.pi * r * (r + h)

@reg("m3", "cone volume = (1/3) pi r^2 h", ["r", "h"])
def volume_cone(r, h): return (1 / 3) * math.pi * r * r * h

@reg("m3", "sphere volume = (4/3) pi r^3", ["r"])
def volume_sphere(r): return (4 / 3) * math.pi * r ** 3

@reg("m2", "sphere surface = 4 pi r^2", ["r"])
def surface_sphere(r): return 4 * math.pi * r * r

@reg("", "Pythagoras: c = sqrt(a^2 + b^2)  (samkon tribhuj)", ["a", "b"])
def pythagoras_hyp(a, b): return math.sqrt(a * a + b * b)

@reg("", "distance 2D = sqrt(dx^2 + dy^2)", ["dx", "dy"])
def distance_2d(dx, dy): return math.sqrt(dx * dx + dy * dy)

@reg("", "distance 3D", ["dx", "dy", "dz"])
def distance_3d(dx, dy, dz): return math.sqrt(dx * dx + dy * dy + dz * dz)

@reg("", "midpoint (ek axis)", ["a", "b"])
def midpoint(a, b): return (a + b) / 2

@reg("", "slope = (y2-y1)/(x2-x1)", ["x1", "y1", "x2", "y2"])
def slope(x1, y1, x2, y2): return (y2 - y1) / (x2 - x1)

@reg("", "line: y = mx + c", ["m", "x", "c"])
def line_y(m, x, c): return m * x + c


# ══════════════ 3. TRIGONOMETRY ══════════════
# "Sin/cos/tan" = tribhuj ke kon aur bhuja ka rishta.

@reg("", "sin(theta)", ["theta_rad"])
def sin_theta(theta_rad): return math.sin(theta_rad)

@reg("", "cos(theta)", ["theta_rad"])
def cos_theta(theta_rad): return math.cos(theta_rad)

@reg("", "tan(theta) = sin/cos", ["theta_rad"])
def tan_theta(theta_rad): return math.tan(theta_rad)

@reg("rad", "degrees -> radians", ["deg"])
def deg_to_rad(deg): return math.radians(deg)

@reg("deg", "radians -> degrees", ["rad"])
def rad_to_deg(rad): return math.degrees(rad)

@reg("", "sin^2 + cos^2 = 1  (hamesha 1)", ["theta_rad"])
def pythagorean_identity(theta_rad):
    return math.sin(theta_rad) ** 2 + math.cos(theta_rad) ** 2

@reg("", "law of cosines: c = sqrt(a^2+b^2-2ab cos C)", ["a", "b", "C_rad"])
def law_cosines_c(a, b, C_rad):
    return math.sqrt(a * a + b * b - 2 * a * b * math.cos(C_rad))

@reg("", "law of sines: a/sin A = b/sin B", ["a", "A_rad", "B_rad"])
def law_sines_b(a, A_rad, B_rad):
    return a * math.sin(B_rad) / math.sin(A_rad)

@reg("", "asin -> angle", ["x"])
def asin_theta(x): return math.asin(max(-1, min(1, x)))

@reg("", "acos -> angle", ["x"])
def acos_theta(x): return math.acos(max(-1, min(1, x)))

@reg("", "atan2 -> angle (quadrant sahi)", ["y", "x"])
def atan2_theta(y, x): return math.atan2(y, x)


# ══════════════ 4. SEQUENCES / SERIES ══════════════
# "Sequence" = number ki line. "Series" = unka jod.

@reg("", "arithmetic nth term: a_n = a + (n-1)d", ["a", "d", "n"])
def arithmetic_nth(a, d, n): return a + (n - 1) * d

@reg("", "arithmetic sum: S = n/2 (2a + (n-1)d)", ["a", "d", "n"])
def arithmetic_sum(a, d, n): return (n / 2) * (2 * a + (n - 1) * d)

@reg("", "geometric nth term: a_n = a r^(n-1)", ["a", "r", "n"])
def geometric_nth(a, r, n): return a * r ** (n - 1)

@reg("", "geometric sum: S = a(1-r^n)/(1-r)", ["a", "r", "n"])
def geometric_sum(a, r, n):
    if abs(r - 1) < 1e-12: return a * n
    return a * (1 - r ** n) / (1 - r)

@reg("", "geometric infinite sum: S = a/(1-r)  (|r|<1)", ["a", "r"])
def geometric_infinite(a, r): return a / (1 - r)

@reg("", "fibonacci nth (Binet formula)", ["n"])
def fibonacci(n):
    phi = (1 + math.sqrt(5)) / 2
    return round((phi ** n - (-phi) ** -n) / math.sqrt(5))

@reg("", "sum 1..n = n(n+1)/2", ["n"])
def sum_natural(n): return n * (n + 1) / 2

@reg("", "sum squares 1..n = n(n+1)(2n+1)/6", ["n"])
def sum_squares(n): return n * (n + 1) * (2 * n + 1) / 6

@reg("", "sum cubes 1..n = (n(n+1)/2)^2", ["n"])
def sum_cubes(n): return (n * (n + 1) / 2) ** 2


# ══════════════ 5. CALCULUS ══════════════
# "Derivative" = kitni tezi badal raha. "Integral" = jod.

@reg("", "power rule: d/dx x^n = n x^(n-1)", ["n", "x"])
def power_rule(n, x): return n * x ** (n - 1)

@reg("", "numerical derivative (central difference)", ["f_at_h", "f_at_minus_h", "h"])
def numerical_derivative(f_at_h, f_at_minus_h, h):
    return (f_at_h - f_at_minus_h) / (2 * h)

@reg("", "trapezoid integration (do point)", ["fa", "fb", "h"])
def trapezoid_integral(fa, fb, h): return (fa + fb) * h / 2

@reg("", "simpson 1/3 (teen point)", ["fa", "fm", "fb", "h"])
def simpson_integral(fa, fm, fb, h): return (h / 3) * (fa + 4 * fm + fb)

@reg("", "chain rule: dy/dx = dy/du x du/dx", ["dy_du", "du_dx"])
def chain_rule(dy_du, du_dx): return dy_du * du_dx

@reg("", "product rule: (uv)' = u'v + uv'", ["u", "du", "v", "dv"])
def product_rule(u, du, v, dv): return du * v + u * dv

@reg("", "quotient rule: (u/v)' = (u'v - uv')/v^2", ["u", "du", "v", "dv"])
def quotient_rule(u, du, v, dv): return (du * v - u * dv) / (v * v)

@reg("", "integral x^n = x^(n+1)/(n+1)", ["n", "x"])
def integral_power(n, x):
    if abs(n + 1) < 1e-12: return math.log(abs(x))
    return x ** (n + 1) / (n + 1)


# ══════════════ 6. STATISTICS ══════════════
# "Mean" = average. "Std dev" = kitna bikhra hua.

@reg("", "mean = sum / n  (average)", ["values"])
def mean(values): return sum(values) / len(values)

@reg("", "median = beech ka number (sorted)", ["values"])
def median(values):
    s = sorted(values); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

@reg("", "mode = sabse zyada aane wala", ["values"])
def mode(values):
    from collections import Counter
    return Counter(values).most_common(1)[0][0]

@reg("", "variance (population) = mean of squared deviations", ["values"])
def variance_pop(values):
    m = mean(values)
    return sum((x - m) ** 2 for x in values) / len(values)

@reg("", "variance (sample) = / (n-1)", ["values"])
def variance_sample(values):
    m = mean(values)
    return sum((x - m) ** 2 for x in values) / (len(values) - 1)

@reg("", "std dev (population) = sqrt(variance)", ["values"])
def std_pop(values): return math.sqrt(variance_pop(values))

@reg("", "std dev (sample)", ["values"])
def std_sample(values): return math.sqrt(variance_sample(values))

@reg("", "z-score = (x - mean) / std  (kitna door)", ["x", "mean", "std"])
def z_score(x, mean, std): return (x - mean) / std

@reg("", "covariance", ["xs", "ys"])
def covariance(xs, ys):
    mx, my = mean(xs), mean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)

@reg("", "pearson r = cov / (sx sy)  (-1..1)", ["xs", "ys"])
def pearson_r(xs, ys):
    return covariance(xs, ys) / (std_pop(xs) * std_pop(ys))

@reg("", "linear regression slope", ["xs", "ys"])
def linreg_slope(xs, ys):
    return covariance(xs, ys) / variance_pop(xs)

@reg("", "linear regression intercept", ["xs", "ys"])
def linreg_intercept(xs, ys):
    return mean(ys) - linreg_slope(xs, ys) * mean(xs)

@reg("", "percentile (sorted values, p 0..100)", ["values", "p"])
def percentile(values, p):
    s = sorted(values); k = (len(s) - 1) * p / 100
    f = math.floor(k); c = math.ceil(k)
    return s[f] if f == c else s[f] * (c - k) + s[c] * (k - f)

@reg("", "combinations C(n,r) = n!/(r!(n-r)!)", ["n", "r"])
def combinations(n, r): return math.comb(int(n), int(r))

@reg("", "permutations P(n,r) = n!/(n-r)!", ["n", "r"])
def permutations(n, r): return math.perm(int(n), int(r))

@reg("", "binomial probability", ["n", "k", "p"])
def binomial_prob(n, k, p):
    return math.comb(int(n), int(k)) * p ** k * (1 - p) ** (n - k)


# ══════════════ 7. LINEAR ALGEBRA ══════════════
# "Vector" = list of numbers. "Matrix" = table.

@reg("", "dot product = sum(a_i b_i)", ["a", "b"])
def dot_product(a, b): return sum(x * y for x, y in zip(a, b))

@reg("", "magnitude (length) = sqrt(sum squares)", ["v"])
def magnitude(v): return math.sqrt(sum(x * x for x in v))

@reg("", "cross product z-component (2D)", ["ax", "ay", "bx", "by"])
def cross_z(ax, ay, bx, by): return ax * by - ay * bx

@reg("", "determinant 2x2 = ad - bc", ["a", "b", "c", "d"])
def det2(a, b, c, d): return a * d - b * c

@reg("", "determinant 3x3", ["a", "b", "c", "d", "e", "f", "g", "h", "i"])
def det3(a, b, c, d, e, f, g, h, i):
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)

@reg("", "cosine similarity = dot / (|a||b|)", ["a", "b"])
def cosine_similarity(a, b):
    return dot_product(a, b) / (magnitude(a) * magnitude(b))

@reg("", "euclidean distance between vectors", ["a", "b"])
def vector_distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

@reg("", "matrix 2x2 multiply (single element)", ["a", "b", "c", "d"])
def matmul_2x2_element(a, b, c, d): return a * b + c * d

@reg("", "trace 2x2 = a + d", ["a", "d"])
def trace2(a, d): return a + d


# ══════════════ 8. NUMBER THEORY ══════════════
@reg("", "GCD (HCF) — do number ka sabse bada common divisor", ["a", "b"])
def gcd(a, b): return math.gcd(int(a), int(b))

@reg("", "LCM = a x b / gcd", ["a", "b"])
def lcm(a, b): return int(abs(a * b) / math.gcd(int(a), int(b)))

@reg("", "factorial n!", ["n"])
def factorial(n): return math.factorial(int(n))

@reg("", "modular exponent: base^exp mod m", ["base", "exp", "m"])
def mod_pow(base, exp, m): return pow(int(base), int(exp), int(m))

@reg("", "is prime? (1 = haan, 0 = nahi)", ["n"])
def is_prime(n):
    n = int(n)
    if n < 2: return 0
    if n < 4: return 1
    if n % 2 == 0: return 0
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0: return 0
    return 1

@reg("", "nth prime (approx, sieve)", ["n"])
def nth_prime_approx(n):
    if n < 1: return 2
    return int(n * (math.log(n) + math.log(math.log(n)))) if n > 3 else [2, 3, 5][n - 1]

@reg("", "phi (Euler totient)", ["n"])
def euler_phi(n):
    n = int(n); r = n; p = 2
    while p * p <= n:
        if n % p == 0:
            while n % p == 0: n //= p
            r -= r // p
        p += 1
    if n > 1: r -= r // n
    return r


# ══════════════ 9. CONVERSIONS ══════════════
@reg("", "rad -> deg", ["rad"])
def rad2deg(rad): return math.degrees(rad)

@reg("", "deg -> rad", ["deg"])
def deg2rad(deg): return math.radians(deg)

@reg("", "log10 -> ln", ["x"])
def log10_to_ln(x): return math.log(x)

@reg("", "ln -> log10", ["x"])
def ln_to_log10(x): return math.log10(x)

@reg("", "dB -> ratio (power)", ["db"])
def db_to_ratio(db): return 10 ** (db / 10)

@reg("", "ratio -> dB (power)", ["ratio"])
def ratio_to_db(ratio): return 10 * math.log10(ratio)



# ── 24 Dec 2026: missing maths formulas (deep research se) ──
# matrix (transpose, inverse, eigenvalues), complex, probability (binomial
# mean/var, normal pdf, poisson), stats (weighted/geo/harmonic mean, range,
# IQR, standard error, CI95), number theory (prime factors, divisor count,
# mod inverse, Catalan, sum odd), geometry (pyramid, prism, cone surface,
# sector, arc, ellipse, perimeter, slope, vertex, sec, double angle).

@reg("", "transpose 2x2 -> flat [a,c,b,d]", ["a", "b", "c", "d"])
def transpose_2x2(a, b, c, d): return [a, c, b, d]

@reg("", "inverse 2x2 = 1/det [d, -b, -c, a]", ["a", "b", "c", "d"])
def inverse_2x2(a, b, c, d):
    det = a * d - b * c
    if det == 0:
        raise ValueError("determinant 0 — inverse nahi")
    return [d / det, -b / det, -c / det, a / det]

@reg("", "eigenvalues 2x2 (real): lambda^2 - tr lambda + det = 0", ["a", "b", "c", "d"])
def eigenvalues_2x2(a, b, c, d):
    tr = a + d
    det = a * d - b * c
    disc = tr * tr - 4 * det
    if disc < 0:
        raise ValueError("complex eigenvalues")
    sq = math.sqrt(disc)
    return [(tr + sq) / 2, (tr - sq) / 2]

@reg("", "complex multiply (a+bi)(c+di) -> [re, im]", ["a_re", "a_im", "b_re", "b_im"])
def complex_mul(a_re, a_im, b_re, b_im):
    return [a_re * b_re - a_im * b_im, a_re * b_im + a_im * b_re]

@reg("", "binomial mean = n p", ["n", "p"])
def binomial_mean(n, p): return n * p

@reg("", "binomial variance = n p (1 - p)", ["n", "p"])
def binomial_variance(n, p): return n * p * (1 - p)

@reg("", "normal pdf = exp(-(x-mu)^2/(2 sigma^2)) / (sigma sqrt(2pi))",
     ["x", "mu", "sigma"])
def normal_pdf(x, mu=0.0, sigma=1.0):
    return math.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))

@reg("", "Poisson P(k) = e^-lam lam^k / k!", ["k", "lam"])
def poisson_prob(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(int(k))

@reg("", "weighted mean = sum(w x)/sum(w)", ["values", "weights"])
def weighted_mean(values, weights):
    return sum(v * w for v, w in zip(values, weights)) / sum(weights)

@reg("", "geometric mean", ["values"])
def geometric_mean(values):
    return math.exp(sum(math.log(v) for v in values) / len(values))

@reg("", "harmonic mean", ["values"])
def harmonic_mean(values):
    return len(values) / sum(1 / v for v in values)

@reg("", "range = max - min", ["values"])
def range_stat(values):
    return max(values) - min(values)

@reg("", "IQR = Q3 - Q1 (linear interpolation)", ["values"])
def iqr(values):
    srt = sorted(values)

    def q(p):
        k = (len(srt) - 1) * p
        f = math.floor(k)
        c = math.ceil(k)
        return srt[f] + (srt[c] - srt[f]) * (k - f)
    return q(0.75) - q(0.25)

@reg("", "standard error = s / sqrt(n)", ["values"])
def standard_error(values):
    n = len(values)
    m = sum(values) / n
    s = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    return s / math.sqrt(n)

@reg("", "95% CI half-width = 1.96 s / sqrt(n)", ["values"])
def ci95_halfwidth(values):
    return 1.96 * standard_error(values)

@reg("", "prime factors list", ["n"])
def prime_factors(n):
    n = int(n)
    out = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out

@reg("", "divisor count", ["n"])
def divisor_count(n):
    n = int(n)
    c = 1
    d = 2
    while d * d <= n:
        e = 0
        while n % d == 0:
            n //= d
            e += 1
        if e:
            c *= e + 1
        d += 1
    if n > 1:
        c *= 2
    return c

@reg("", "modular inverse a^-1 mod m (extended Euclid)", ["a", "m"])
def mod_inverse(a, m):
    t, newt = 0, 1
    r, newr = m, a % m
    while newr:
        q = r // newr
        t, newt = newt, t - q * newt
        r, newr = newr, r - q * newr
    if r != 1:
        raise ValueError("inverse nahi hai")
    return t % m

@reg("", "Catalan C_n = C(2n,n)/(n+1)", ["n"])
def catalan(n):
    n = int(n)
    return math.comb(2 * n, n) // (n + 1)

@reg("", "sum of first n odd numbers = n^2", ["n"])
def sum_odd(n): return n * n

@reg("", "pyramid volume = (1/3) base_area height", ["base_area", "height"])
def volume_pyramid(base_area, height): return base_area * height / 3

@reg("", "prism volume = base_area height", ["base_area", "height"])
def volume_prism(base_area, height): return base_area * height

@reg("", "cone surface = pi r (r + l)", ["r", "l"])
def surface_cone(r, l): return math.pi * r * (r + l)

@reg("", "sector area = 0.5 r^2 theta (rad)", ["r", "theta_rad"])
def area_sector(r, theta_rad): return 0.5 * r * r * theta_rad

@reg("", "arc length = r theta (rad)", ["r", "theta_rad"])
def arc_length(r, theta_rad): return r * theta_rad

@reg("", "ellipse area = pi a b", ["a", "b"])
def area_ellipse(a, b): return math.pi * a * b

@reg("", "rectangle perimeter = 2(l + w)", ["l", "w"])
def perimeter_rect(l, w): return 2 * (l + w)

@reg("", "slope = (y2 - y1)/(x2 - x1)", ["x1", "y1", "x2", "y2"])
def slope_from_points(x1, y1, x2, y2): return (y2 - y1) / (x2 - x1)

@reg("", "quadratic vertex x = -b/(2a)", ["a", "b"])
def quadratic_vertex_x(a, b): return -b / (2 * a)

@reg("", "sec theta = 1/cos", ["theta_rad"])
def sec_theta(theta_rad): return 1 / math.cos(theta_rad)

@reg("", "double angle sin 2x = 2 sin x cos x", ["theta_rad"])
def double_angle_sin(theta_rad): return 2 * math.sin(theta_rad) * math.cos(theta_rad)


# ══════════════ CLI ══════════════
def main():
    import sys
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "list"):
        print(f"MATHX — {len(F_)} sutra\n")
        for name, (fn, unit, desc, params) in sorted(F_.items()):
            print(f"  {name:26s} [{unit or '-'}] {desc}")
            print(f"  {'':26s} params: {', '.join(params)}")
        return 0
    if args[0] == "selftest":
        return selftest()
    if args[0] == "run" and len(args) >= 2:
        name = args[1]
        if name not in F_:
            print(f"nahi mila: {name}"); return 1
        fn, unit, desc, params = F_[name]
        kw = {}
        for a in args[2:]:
            if "=" in a:
                k, v = a.split("=", 1)
                try: kw[k] = float(v)
                except ValueError: kw[k] = v
        missing = [p for p in params if p not in kw]
        if missing:
            print(f"chahiye: {', '.join(missing)}"); return 1
        print(f"{desc}\n  = {fn(**kw)} {unit}")
        return 0
    print("usage: python3 mathx.py [list|selftest|run <name> k=v ...]")
    return 0


def selftest():
    checks = [
        ("quadratic x^2-3x+2", lambda: quadratic_root_plus(1, -3, 2), 2.0, 1e-9),
        ("quadratic root2", lambda: quadratic_root_minus(1, -3, 2), 1.0, 1e-9),
        ("discriminant 1,2,1", lambda: discriminant(1, 2, 1), 0.0, 1e-9),
        ("sum roots", lambda: sum_roots(1, -3), 3.0, 1e-9),
        ("circle area r=1", lambda: area_circle(1), math.pi, 1e-9),
        ("sphere volume r=1", lambda: volume_sphere(1), 4 * math.pi / 3, 1e-9),
        ("pythagoras 3,4", lambda: pythagoras_hyp(3, 4), 5.0, 1e-9),
        ("distance 3,4", lambda: distance_2d(3, 4), 5.0, 1e-9),
        ("heron 3,4,5", lambda: area_triangle_heron(3, 4, 5), 6.0, 1e-9),
        ("sin 90deg", lambda: sin_theta(deg_to_rad(90)), 1.0, 1e-9),
        ("cos 0", lambda: cos_theta(0), 1.0, 1e-9),
        ("identity", lambda: pythagorean_identity(0.7), 1.0, 1e-9),
        ("fibonacci 10", lambda: fibonacci(10), 55.0, 1e-9),
        ("sum 1..10", lambda: sum_natural(10), 55.0, 1e-9),
        ("sum squares 1..10", lambda: sum_squares(10), 385.0, 1e-9),
        ("power rule x^3", lambda: power_rule(3, 2), 12.0, 1e-9),
        # Simpson constant f=1, h=1 -> (h/3)(1+4+1) = 2. Meri expect 1 GALAT thi,
        # formula sahi hai. (Integral of 1 over [0,2] = 2.)
        ("simpson constant", lambda: simpson_integral(1, 1, 1, 1), 2.0, 1e-9),
        ("mean 1,2,3", lambda: mean([1, 2, 3]), 2.0, 1e-9),
        ("median 1,2,3", lambda: median([1, 2, 3]), 2.0, 1e-9),
        ("std 2,4,4,4,5,5,7,9", lambda: std_pop([2, 4, 4, 4, 5, 5, 7, 9]), 2.0, 1e-6),
        ("C(5,2)", lambda: combinations(5, 2), 10.0, 1e-9),
        ("P(5,2)", lambda: permutations(5, 2), 20.0, 1e-9),
        ("dot 1,2 . 3,4", lambda: dot_product([1, 2], [3, 4]), 11.0, 1e-9),
        ("det2", lambda: det2(1, 2, 3, 4), -2.0, 1e-9),
        ("gcd 12,18", lambda: gcd(12, 18), 6.0, 1e-9),
        ("lcm 4,6", lambda: lcm(4, 6), 12.0, 1e-9),
        ("factorial 5", lambda: factorial(5), 120.0, 1e-9),
        ("is_prime 17", lambda: is_prime(17), 1.0, 1e-9),
        ("is_prime 18", lambda: is_prime(18), 0.0, 1e-9),
        ("cosine sim same", lambda: cosine_similarity([1, 0], [1, 0]), 1.0, 1e-9),
        # ── naye verified (RULE 19) ──
        ("sum roots", lambda: sum_roots(1, -3), 3.0, 1e-9),
        ("product roots", lambda: product_roots(1, 2), 2.0, 1e-9),
        ("log product", lambda: log_product(2, 3), math.log(6), 1e-9),
        ("log quotient", lambda: log_quotient(6, 2), math.log(3), 1e-9),
        ("log power", lambda: log_power(2, 3), 3*math.log(2), 1e-9),
        ("log base", lambda: log_base(8, 2), 3.0, 1e-9),
        ("simple interest", lambda: simple_interest(100, 0.1, 2), 20.0, 1e-9),
        ("percent change", lambda: percent_change(100, 110), 10.0, 1e-9),
        ("area triangle", lambda: area_triangle(4, 3), 6.0, 1e-9),
        ("circumference", lambda: circumference(1), 2*math.pi, 1e-9),
        ("area trapezoid", lambda: area_trapezoid(2, 4, 3), 9.0, 1e-9),
        ("area parallelogram", lambda: area_parallelogram(3, 4), 12.0, 1e-9),
        ("volume cylinder", lambda: volume_cylinder(1, 1), math.pi, 1e-9),
        ("surface cylinder", lambda: surface_cylinder(1, 1), 4*math.pi, 1e-9),
        ("volume cone", lambda: volume_cone(1, 3), math.pi, 1e-9),
        ("surface sphere", lambda: surface_sphere(1), 4*math.pi, 1e-9),
        ("distance 3d", lambda: distance_3d(2, 3, 6), 7.0, 1e-9),
        ("midpoint", lambda: midpoint(2, 4), 3.0, 1e-9),
        ("slope", lambda: slope(0, 0, 2, 4), 2.0, 1e-9),
        ("line y", lambda: line_y(2, 3, 1), 7.0, 1e-9),
        ("tan 0", lambda: tan_theta(0), 0.0, 1e-9),
        ("rad to deg", lambda: rad_to_deg(math.pi), 180.0, 1e-9),
        ("deg to rad", lambda: deg_to_rad(180), math.pi, 1e-9),
        ("law cosines 90", lambda: law_cosines_c(3, 4, math.pi/2), 5.0, 1e-9),
        ("law sines", lambda: law_sines_b(2, math.pi/2, math.pi/6), 1.0, 1e-9),
        ("asin", lambda: asin_theta(1), math.pi/2, 1e-9),
        ("acos", lambda: acos_theta(0), math.pi/2, 1e-9),
        ("atan2", lambda: atan2_theta(1, 1), math.pi/4, 1e-9),
        ("arithmetic nth", lambda: arithmetic_nth(1, 2, 5), 9.0, 1e-9),
        ("arithmetic sum", lambda: arithmetic_sum(1, 2, 5), 25.0, 1e-9),
        ("geometric nth", lambda: geometric_nth(1, 2, 4), 8.0, 1e-9),
        ("geometric sum", lambda: geometric_sum(1, 2, 3), 7.0, 1e-9),
        ("geometric inf", lambda: geometric_infinite(1, 0.5), 2.0, 1e-9),
        ("sum cubes", lambda: sum_cubes(3), 36.0, 1e-9),
        ("numerical deriv", lambda: numerical_derivative(1.0, -1.0, 1.0), 1.0, 1e-9),
        ("trapezoid", lambda: trapezoid_integral(1, 1, 2), 2.0, 1e-9),
        ("chain rule", lambda: chain_rule(2, 3), 6.0, 1e-9),
        ("product rule", lambda: product_rule(2, 1, 3, 1), 5.0, 1e-9),
        ("quotient rule", lambda: quotient_rule(2, 1, 3, 1), 1/9, 1e-9),
        ("integral power", lambda: integral_power(2, 3), 9.0, 1e-9),
        ("mode", lambda: mode([1, 2, 2, 3]), 2.0, 1e-9),
        ("variance pop", lambda: variance_pop([2, 4, 4, 4, 5, 5, 7, 9]), 4.0, 1e-9),
        ("variance sample", lambda: variance_sample([2, 4, 4, 4, 5, 5, 7, 9]), 32/7, 1e-6),
        ("std sample", lambda: std_sample([2, 4, 4, 4, 5, 5, 7, 9]), math.sqrt(32/7), 1e-6),
        ("z score", lambda: z_score(5, 3, 2), 1.0, 1e-9),
        ("covariance same", lambda: covariance([1, 2, 3], [1, 2, 3]), variance_pop([1, 2, 3]), 1e-9),
        ("pearson perfect", lambda: pearson_r([1, 2, 3], [1, 2, 3]), 1.0, 1e-6),
        ("linreg slope", lambda: linreg_slope([1, 2, 3], [2, 4, 6]), 2.0, 1e-6),
        ("linreg intercept", lambda: linreg_intercept([1, 2, 3], [2, 4, 6]), 0.0, 1e-6),
        ("percentile", lambda: percentile([1, 2, 3, 4], 50), 2.5, 1e-9),
        ("binomial", lambda: binomial_prob(2, 1, 0.5), 0.5, 1e-9),
        ("cross z", lambda: cross_z(1, 0, 0, 1), 1.0, 1e-9),
        ("det3 identity", lambda: det3(1,0,0, 0,1,0, 0,0,1), 1.0, 1e-9),
        ("vector distance", lambda: vector_distance([0, 0], [3, 4]), 5.0, 1e-9),
        ("trace2", lambda: trace2(3, 5), 8.0, 1e-9),
        ("mod pow", lambda: mod_pow(2, 10, 1000), 24.0, 1e-9),
        ("euler phi", lambda: euler_phi(10), 4.0, 1e-9),
        ("db to ratio", lambda: db_to_ratio(10), 10.0, 1e-9),
        ("ratio to db", lambda: ratio_to_db(10), 10.0, 1e-9),
        ("rad2deg", lambda: rad2deg(math.pi), 180.0, 1e-9),
        ("deg2rad", lambda: deg2rad(180), math.pi, 1e-9),
        ("log10 to ln", lambda: log10_to_ln(100), math.log(100), 1e-9),
        ("ln to log10", lambda: ln_to_log10(100), 2.0, 1e-9),
        # ── 24 Dec 2026: baaki 4 (RULE 19) ──
        ("compound interest 100 10% 1yr 2", lambda: compound_interest(100, 0.1, 1, 2), 121.0, 1e-9),
        ("magnitude 3,4", lambda: magnitude([3, 4]), 5.0, 1e-9),
        ("matmul 2x2 element", lambda: matmul_2x2_element(1, 2, 3, 4), 14.0, 1e-9),
        ("nth prime approx 10", lambda: nth_prime_approx(10), 31.0, 1e-9),
        # ── 24 Dec 2026: 31 naye formula (missing maths) ──
        ("transpose 2x2 [1]", lambda: transpose_2x2(1, 2, 3, 4)[1], 3.0, 1e-9),
        ("inverse 2x2 [1]", lambda: inverse_2x2(4, 7, 2, 6)[1], -0.7, 1e-9),
        ("eigenvalues 2x2", lambda: eigenvalues_2x2(2, 0, 0, 3)[0], 3.0, 1e-9),
        ("complex mul re", lambda: complex_mul(1, 2, 3, 4)[0], -5.0, 1e-9),
        ("binomial mean", lambda: binomial_mean(10, 0.5), 5.0, 1e-9),
        ("binomial variance", lambda: binomial_variance(10, 0.5), 2.5, 1e-9),
        ("normal pdf 0", lambda: normal_pdf(0, 0, 1), 0.398942, 1e-6),
        ("poisson 0,1", lambda: poisson_prob(0, 1), 0.367879, 1e-6),
        ("weighted mean", lambda: weighted_mean([1, 2], [1, 3]), 1.75, 1e-9),
        ("geometric mean", lambda: geometric_mean([1, 4]), 2.0, 1e-9),
        ("harmonic mean", lambda: harmonic_mean([1, 4]), 1.6, 1e-9),
        ("range", lambda: range_stat([1, 5, 3]), 4.0, 1e-9),
        ("iqr", lambda: iqr([1, 2, 3, 4]), 1.5, 1e-9),
        ("standard error", lambda: standard_error([1, 2, 3]), 0.57735, 1e-4),
        ("ci95 halfwidth", lambda: ci95_halfwidth([1, 2, 3]), 1.1316, 1e-3),
        ("prime factors 12", lambda: prime_factors(12)[0], 2.0, 1e-9),
        ("divisor count 12", lambda: divisor_count(12), 6.0, 1e-9),
        ("mod inverse 3 mod 7", lambda: mod_inverse(3, 7), 5.0, 1e-9),
        ("catalan 5", lambda: catalan(5), 42.0, 1e-9),
        ("sum odd 5", lambda: sum_odd(5), 25.0, 1e-9),
        ("pyramid volume", lambda: volume_pyramid(10, 3), 10.0, 1e-9),
        ("prism volume", lambda: volume_prism(10, 3), 30.0, 1e-9),
        ("cone surface", lambda: surface_cone(1, 1), 6.28319, 1e-6),
        ("sector area", lambda: area_sector(2, 1), 2.0, 1e-9),
        ("arc length", lambda: arc_length(2, 1), 2.0, 1e-9),
        ("ellipse area", lambda: area_ellipse(2, 3), 18.8496, 1e-5),
        ("perimeter rect", lambda: perimeter_rect(2, 3), 10.0, 1e-9),
        ("slope points", lambda: slope_from_points(0, 0, 2, 4), 2.0, 1e-9),
        ("quadratic vertex x", lambda: quadratic_vertex_x(1, -4), 2.0, 1e-9),
        ("sec theta 0", lambda: sec_theta(0), 1.0, 1e-9),
        ("double angle sin pi/4", lambda: double_angle_sin(math.pi / 4), 1.0, 1e-9),
    ]
    ok = 0
    for name, fn, expect, tol in checks:
        try:
            got = fn()
            good = abs(got - expect) <= tol * max(1, abs(expect))
            print(f"{'PASS' if good else 'FAIL'} {name:30s} got={got:.6g} expect={expect:.6g}")
            ok += good
        except Exception as ex:
            print(f"FAIL {name:30s} {ex}")
    print(f"\n{ok}/{len(checks)} pass")
    return 0 if ok == len(checks) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
