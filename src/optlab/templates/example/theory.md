# Theory: {{TITLE}}

> Template. Replace every section but keep the structure: `optlab check` looks for the *Hand-worked example* section.

## 1. The problem
Minimize the sphere function `f(x) = x1^2 + x2^2` on the box `[-5, 5]^2`. The optimum is `f(0, 0) = 0`.

## 2. The idea
Mutate the current best point with Gaussian noise and keep improvements (a (1+lambda) evolution strategy without adaptation).

## 3. Equations
```
x' = x + sigma * z,   z ~ N(0, I)
```

| Symbol | Meaning | Effect |
|---|---|---|
| `sigma` | mutation step size | too small = slow, too large = erratic |
| `lambda` | candidates per iteration | more = better steps, higher cost |

## 4. Algorithm
```
x <- start
repeat n_iter times:
    create lambda candidates x' = x + sigma * z
    if the best candidate beats x: x <- that candidate
```

## 5. Hand-worked example
Start `x = (3, 4)`, so `f(x) = 25`. Step `sigma = 1`.

| candidate | noise z | x' = x + sigma * z | f(x') | accepted? |
|---|---|---|---|---|
| 1 | (-1, -1.5) | (2, 2.5) | 4 + 6.25 = **10.25** | yes (10.25 < 25) |
| 2 | (0.5, 1) | (3.5, 5) | 12.25 + 25 = 37.25 | no (37.25 > 25) |

After this iteration the point moves to `(2, 2.5)` with `f = 10.25`.

## 6. Common pitfalls
- One run proves nothing: stochastic algorithms need several seeds.
- Compare with a baseline that uses the same evaluation budget.

## 7. Further reading
Add 1 to 2 primary sources here.
