# Analytical adoption models

## Assumptions and units

A fixed population of $N>0$ potential adopters mixes uniformly. Adoption is
irreversible and each person adopts once. The continuous count $A(t)$ starts
at $0\le A_0\le N$. Time $t\ge0$ is in months. Each remaining person adopts
at a rate equal to a constant external contribution $p$ plus a social
contribution proportional to the adopted fraction $F=A/N$. Both $p$ and $q$
are nonnegative and measured in inverse months. Multiplying by the remaining
population gives the rate in adopters per month.

$$
\frac{dA}{dt}=(p+qA/N)(N-A),\qquad
\frac{dF}{dt}=(p+qF)(1-F)=g(F).
$$

The scenarios use illustrative parameters. Aggregate registrations alone
cannot identify which individuals influenced others.

## Separation and exact solution

Let $F_0=A_0/N$ and $k=p+q$. For a growing trajectory, separate variables
and use partial fractions.

$$
\frac{dF}{(p+qF)(1-F)}=dt,\qquad
\frac{1}{(p+qF)(1-F)}
=\frac{1}{k}\left(\frac{q}{p+qF}+\frac{1}{1-F}\right).
$$

Integrating from $F_0$ to $F(t)$ gives

$$
\ln\left(\frac{p+qF}{1-F}\right)-\ln R_0=kt,
\qquad R_0=\frac{p+qF_0}{1-F_0}.
$$

Set $E=e^{-kt}$. Rearranging $E(p+qF)=R_0(1-F)$ yields

$$
A(t)=N\frac{R_0-pE}{R_0+qE}.
$$

For numerical evaluation let $D=p+qF_0$. Subtracting the initial state
and clearing the factor $1-F_0$ gives the equivalent expression

$$
A(t)=A_0+(N-A_0)\frac{D(1-E)}{D+q(1-F_0)E}.
$$

The implementation uses a decaying exponential and evaluates $1-E$ with
`expm1` to retain precision near zero. Extended precision where available
reduces overflow risk. Constant solutions bypass division.

## Equilibria, stability and limiting cases

- If $k>0$, saturation $F=1$ is attracting since $g'(1)=-k<0$.
  An initially saturated population stays saturated.
- For $q>0$ the other root is $-p/q$, outside the physical interval when
  $p>0$. When $p=0$, zero is unstable since $g'(0)=q>0$, yet without a
  seed the population remains at zero. For $A_0>0$ the solution is logistic.

$$
A(t)=\frac{N}{1+(N/A_0-1)e^{-qt}}.
$$

- For $q=0$ and $p>0$, external influence alone gives
  $A(t)=N-(N-A_0)e^{-pt}$. A positive external rate permits growth from zero.
- When $p=q=0$, every state is a neutral equilibrium.
  Every growing solution increases toward $N$ and stays below it at finite time.

## Inflection and peak rate

Differentiating again gives $A''=A'(q-p-2qF)$. On a growing path with
$q>p$ and $F_0<F_{\mathrm{peak}}$, acceleration changes from positive to
negative. Substituting this fraction into the integrated equation gives

$$
F_{\mathrm{peak}}=\frac{q-p}{2q},\qquad
t_{\mathrm{peak}}=\frac{1}{p+q}
\ln\left(\frac{q(1-F_0)}{p+qF_0}\right).
$$

The peak count is $NF_{\mathrm{peak}}$ and the peak rate is
$N(p+q)^2/(4q)$. Otherwise the earliest maximum on $t\ge0$ occurs at
zero, with count $A_0$ and rate $Ng(F_0)$. This includes constant paths.

## First passage to a target

For $F_0<f<1$ on a growing path, substitute $F=f$ into the integrated equation.

$$
t_f=\frac{1}{k}\ln\left(\frac{p+qf}{(1-f)R_0}\right)
=\frac{1}{k}\ln\left(1+\frac{k(f-F_0)}{(1-f)D}\right).
$$

The second form uses `log1p` for nearby targets. Already attained targets
return zero. Higher targets on constant paths and full saturation from
below return infinity. Fractions outside $[0,1]$ are invalid.

## Numerical verification

The tests integrate the original ODE independently with SciPy DOP853 over
150 months. They also compare the instantaneous rate with the centered
difference $[A(t+h)-A(t-h)]/(2h)$. Taylor expansion cancels the even powers
in the numerator, leaving an error of order $h^2$ after division. Halving
$h$ should therefore reduce the error by a factor of four before roundoff dominates.
