# Variance Estimation in LC-MS via Finite Differences (Concise)

Goal: estimate noise variance as a function of signal intensity from LC-MS traces using finite differences, and understand the leading (lowest-order) systematic biases.

We observe a discrete-time series

$$
Y_i = \mu_i + \epsilon_i,
$$

To model it, we assume the following in the main text:

1. Heteroskedastic noise model:

$$
v(\mu) = \mathrm{Var}(\epsilon \mid \mu) = \sigma_0^2 + \alpha\,\mu + \beta\,\mu^2.
$$

2. Approximate stationarity across retention time and mass spectrum: $(\sigma_0^2,\alpha,\beta)$ do not change much over the local window used for estimation.

3. Temporal dependence is absent or weak: either independent noise, or $|\rho(k)|\ll 1$ for $k\ge 1$:

$$
\mathrm{Cov}(\epsilon_i,\epsilon_{i+\ell}) \approx \sqrt{v_i\,v_{i+\ell}}\,\rho(\ell),\qquad \rho(0)=1.
$$

4. Smoothness and scale separation: $\mu(t)$ and $v(t)$ are smooth, and sampling is fine relative to peak width ($h/W\ll 1$).

## Estimator (use centered second difference)

Use the centered second difference

$$
\Delta^2 Y_i := Y_{i+1} - 2Y_i + Y_{i-1}.
$$

and the variance proxy

$$
\widehat v_i := \frac{(\Delta^2 Y_i)^2}{6}.
$$

Why this stencil (very briefly): it is symmetric (no $O(h)$ terms), has small variance-kernel width (small leading heteroskedastic leakage), and pushes signal leakage to higher order.


## 3) Main leading-order results (centered $\Delta^2$)

Define the estimation error in the variance proxy

$$
\Delta K_i := \mathbb{E}[\widehat v_i \mid \mu] - v_i.
$$

Let $h$ be the sampling step and interpret $\mu_i \approx \mu(t_i)$, $v_i \approx v(\mu(t_i))$.

Write

$$
\Delta^2 Y_i = \underbrace{\Delta^2 \mu_i}_{B_i} + \underbrace{\Delta^2 \epsilon_i}_{N_i}.
$$

Then

$$
\mathbb{E}[\widehat v_i \mid \mu]
= \frac{1}{6}\,\mathbb{E}\!\left[(B_i+N_i)^2 \mid \mu\right]
= \frac{B_i^2}{6} + \frac{\mathbb{E}[N_i^2 \mid \mu]}{6},
$$

because $\mathbb{E}[N_i\mid\mu]=0$ so the cross term vanishes.

### Independent noise (conditional on $\mu$)

For independent noise with $\mathrm{Var}(\epsilon_{i+j}\mid\mu)=v_{i+j}$,

$$
\mathbb{E}[N_i^2\mid\mu]
= \mathbb{E}\!\left[(\epsilon_{i+1}-2\epsilon_i+\epsilon_{i-1})^2\mid\mu\right]
= v_{i+1}+4v_i+v_{i-1}.
$$

Hence

$$
\frac{\mathbb{E}[N_i^2\mid\mu]}{6}
= \frac{v_{i+1}+4v_i+v_{i-1}}{6}
= v_i + \frac{h^2}{6}v''(t_i) + O(h^4).
$$

Also, for centered $\Delta^2$,

$$
B_i = h^2\mu''(t_i)+O(h^3)
\quad\Rightarrow\quad
\frac{B_i^2}{6}=\frac{h^4}{6}(\mu''(t_i))^2+O(h^5).
$$

Therefore

$$
\mathbb{E}[\widehat v_i \mid \mu]
= v_i + \frac{h^2}{6}\,v''(t_i) + \frac{h^4}{6}\,(\mu''(t_i))^2 + O(h^4),
$$

and the leading pieces are

$$
\Delta K_{i,\mathrm{var}} \approx \frac{h^2}{6}\,v''(t_i),\qquad
\Delta K_{i,\mathrm{sig}} \approx \frac{h^4}{6}\,(\mu''(t_i))^2,\qquad
\Delta K_i \approx \Delta K_{i,\mathrm{var}}+\Delta K_{i,\mathrm{sig}}.
$$

### Relative bias (independent-noise simplification)

Assume no temporal correlation in the reported relative-bias formulas (set $\rho(k)=0$):

$$
\mathrm{RelBias}_i := \frac{\Delta K_i}{v_i}
\approx \frac{\frac{h^2}{6}v''(t_i)}{v_i}.
$$

With $v(\mu)=\sigma_0^2+\alpha\mu+\beta\mu^2$,

$$
v''(t) = 2\beta\,(\mu'(t))^2 + (\alpha + 2\beta\mu(t))\,\mu''(t).
$$

### Relative bias with characteristic peak width $W$

Assume each peak has approximately fixed width $W$ and write locally

$$
\mu(t)=A\,f\!\left(\frac{t-t_0}{W}\right),
$$

where $A$ is local amplitude and $f$ is a dimensionless peak shape ($O(1)$ values/derivatives). Then

$$
\mu'(t)=\frac{A}{W}f',\qquad
\mu''(t)=\frac{A}{W^2}f'',
$$

so

$$
v''(t)=\frac{1}{W^2}\left[2\beta A^2(f')^2 + A(\alpha+2\beta A f)f''\right].
$$

Plugging into relative bias gives

$$
\mathrm{RelBias}
\approx
\frac{h^2}{6W^2}\,
\frac{2\beta A^2(f')^2 + A(\alpha+2\beta A f)f''}
{\sigma_0^2+\alpha A f+\beta A^2 f^2}.
$$

Useful limits:

1. Noise-floor dominated ($\sigma_0^2\gg \alpha A,\beta A^2$):
$$
\mathrm{RelBias}\approx
\frac{h^2}{6W^2}\frac{\alpha A f''}{\sigma_0^2},
$$
so curvature bias is small ($\propto A$).

2. Linear-variance dominated ($\alpha A\gg \sigma_0^2,\beta A^2$):
$$
\mathrm{RelBias}\approx
\frac{h^2}{6W^2}\frac{f''}{f},
$$
approximately amplitude-independent.

3. Quadratic-variance dominated ($\beta A^2\gg \sigma_0^2,\alpha A$):
$$
\mathrm{RelBias}\approx
\frac{h^2}{3W^2}\left[\frac{(f')^2}{f^2}+\frac{f''}{f}\right],
$$
also amplitude-independent, with magnitude set mainly by $(h/W)^2$ and shape curvature.


## 4) Practical fitting procedure (small-bin approximation)

Start from the previously defined variance-proxy points and bin them into bin-level points, with $y_i:=\widehat v_i$.

To fit $v$ as a function of intensity, define an intensity coordinate from the same local window

$$
x_i:=\frac{Y_{i-1}+Y_i+Y_{i+1}}{3},
$$

and bin indices $i$ by $x_i$ (e.g., quantile bins). Each bin $b$ is represented by one summary point.
Since $\mathbb{E}[\epsilon_i\mid\mu]=0$,

$$
\mathbb{E}[x_i\mid\mu]
=\frac{\mu_{i-1}+\mu_i+\mu_{i+1}}{3},
$$

so under local smoothness (small variation of $\mu$ over one step), $\mathbb{E}[x_i\mid\mu]\approx \mu_i$, and therefore $\bar x_b\approx \bar\mu_b$ in expectation.

For each bin $b$ with $n_b$ points, compute

$$
\bar x_b:=\frac{1}{n_b}\sum_{i\in b}x_i,\qquad
s_{x,b}^2:=\frac{1}{n_b}\sum_{i\in b}(x_i-\bar x_b)^2,\qquad
\bar y_b:=\frac{1}{n_b}\sum_{i\in b}y_i,
$$

and sample spread of the response

$$
s_{y,b}^2:=\frac{1}{n_b-1}\sum_{i\in b}(y_i-\bar y_b)^2.
$$

From Section 3 (independent-noise case), pointwise

$$
\mathbb{E}[y_i\mid \mu_i]
= v(\mu_i)+\Delta K_i
= \sigma_0^2+\alpha\mu_i+\beta\mu_i^2+\Delta K_i.
$$

Averaging inside bin $b$ gives

$$
\mathbb{E}[\bar y_b]
= \sigma_0^2+\alpha\,\overline{\mu}_b+\beta\!\left(\overline{\mu}_b^2+s_{\mu,b}^2\right)+\overline{\Delta K}_b,
$$

where $s_{\mu,b}^2:=\mathrm{Var}(\mu\mid b)$.

Hence the non-narrow-bin (Jensen) correction is exact for quadratic $v$:

$$
J_b:=\mathbb{E}[v(\mu)\mid b]-v(\overline{\mu}_b)=\beta\,s_{\mu,b}^2.
$$

Using $x_i$ as proxy for $\mu_i$, the practical fitting equation is

$$
\bar y_b \approx \sigma_0^2+\alpha\,\bar x_b+\beta\!\left(\bar x_b^2+s_{x,b}^2\right)+\Delta K_b.
$$

So if one fits only with $v(\bar x_b)$, the omitted finite-bin-width term is approximately $\beta s_{x,b}^2$.
The bias term also does not disappear under binning; it carries through as $\Delta K_b$.

Under the independent heteroscedastic assumption,

$$
\mathrm{Var}(\bar y_b)=\frac{1}{n_b^2}\sum_{i\in b}\mathrm{Var}(y_i\mid x_i).
$$

For narrow bins, $\mathrm{Var}(y_i\mid x_i)$ is nearly constant inside $b$, so use

$$
\widehat{\mathrm{Var}}(\bar y_b)\approx \frac{s_{y,b}^2}{n_b},
\qquad
w_b:=\frac{1}{\widehat{\mathrm{Var}}(\bar y_b)}
\approx \frac{n_b}{s_{y,b}^2+\varepsilon},
$$

with small $\varepsilon>0$ for numerical stability.

Define

$$
\phi_b:=\begin{bmatrix}1\\ \bar x_b\\ \bar x_b^2+s_{x,b}^2\end{bmatrix},\quad
\theta:=\begin{bmatrix}\sigma_0^2\\ \alpha\\ \beta\end{bmatrix},\quad
\mathbf{\bar y}:=(\bar y_b)_b,
$$

and stack rows $\phi_b^\top$ into $X$, with $W:=\mathrm{diag}(w_b)$.
In practice, $\Delta K_b$ is unknown and is treated as an unmodeled nuisance term (not an estimated parameter).
The implemented fit is

Estimate $\theta$ by weighted least squares:

$$
\hat\theta
=\arg\min_{\theta}
(\mathbf{\bar y}-X\theta)^\top
W
(\mathbf{\bar y}-X\theta),
$$

with optional constraints $\sigma_0^2\ge 0$ and $\beta\ge 0$.
The underlying bin-level relation is $\bar y_b=\phi_b^\top\theta_0+\Delta K_b+u_b$, where $u_b$ is a mean-zero random bin-level residual (typically assume $\mathbb{E}[u_b\mid\phi_b]=0$). Without explicit $\Delta K_b$ correction, the fitted parameter is generally pseudo-true rather than exactly $\theta_0$.

In the Gaussian-noise proxy regime, $s_{y,b}^2\approx 2\bar y_b^2$, so these weights are approximately relative-error weights but remain data-driven (no iterative $\theta$-dependent reweighting required).

If $\Delta K_b$ is not explicitly modeled, the optimizer targets a pseudo-true parameter $\theta^*$ rather than $\theta_0$, with shift

$$
\theta^*-\theta_0
=\Big(\mathbb{E}[w_b\phi_b\phi_b^\top]\Big)^{-1}\mathbb{E}[w_b\phi_b\Delta K_b].
$$

Under the approximation $\Delta K_b\approx r\,\nu_b$ with nearly constant relative bias $r$ and $\nu_b=\phi_b^\top\theta_0$, this simplifies to

$$
\theta^*\approx (1+r)\theta_0,
$$

so all fitted coefficients are approximately scaled by the same relative factor.


## Appendix A) General linear-operator derivation (to $O(h^2)$)

This appendix derives the leading bias terms for a general linear finite-difference operator, and defines the two moment families:

- $m_k$: moments controlling signal leakage (from $\mu$).
- $M_k$: moments controlling variance leakage (from heteroskedastic $v$).

### A1) Define the operator and estimator

Let $J \subset \mathbb{Z}$ be a finite index set and $c_j \in \mathbb{R}$ stencil coefficients. Define the linear operator

$$
(LY)_i := \sum_{j\in J} c_j\,Y_{i+j}.
$$

Let

$$
C := \sum_{j\in J} c_j^2,\qquad w_j := \frac{c_j^2}{C}\quad (\Rightarrow \sum_j w_j = 1).
$$

Define the variance proxy estimator

$$
\widehat v_i := \frac{((LY)_i)^2}{C}.
$$

Decompose $Y_i=\mu_i+\epsilon_i$ and set

$$
B_i := (L\mu)_i = \sum_j c_j\,\mu_{i+j},
\qquad
N_i := (L\epsilon)_i = \sum_j c_j\,\epsilon_{i+j}.
$$

Then

$$
(LY)_i = B_i + N_i,
\qquad
\widehat v_i = \frac{(B_i+N_i)^2}{C}.
$$

Assume conditional mean-zero noise $\mathbb{E}[\epsilon_{i+j}\mid\mu]=0$. Then $\mathbb{E}[N_i\mid\mu]=0$ and $\mathbb{E}[B_iN_i\mid\mu]=0$, so

$$
\mathbb{E}[\widehat v_i\mid\mu]
= \frac{B_i^2}{C} + \frac{\mathbb{E}[N_i^2\mid\mu]}{C}.
$$

Independent noise term:

If $\epsilon_k$ are conditionally independent with $\mathrm{Var}(\epsilon_k\mid\mu)=v_k$, then

$$
\mathbb{E}[N_i^2\mid\mu] = \sum_j c_j^2\,v_{i+j}
\quad\Rightarrow\quad
\frac{\mathbb{E}[N_i^2\mid\mu]}{C} = \sum_j w_j\,v_{i+j}.
$$

Thus

$$
\mathbb{E}[\widehat v_i\mid\mu]
= \underbrace{\sum_j w_j\,v_{i+j}}_{\text{variance leakage}}
+ \underbrace{\frac{B_i^2}{C}}_{\text{signal leakage}}.
$$


### A2) Variance leakage and the $M_k$ moments

Write $v_{i+j}\approx v(t_i+jh)$ and Taylor expand:

$$
v(t_i+jh)=v(t_i)+jh\,v'(t_i)+\frac{(jh)^2}{2}\,v''(t_i)+O(h^3).
$$

Insert into $\sum_j w_j v_{i+j}$:

$$
\sum_j w_j v(t_i+jh)
= v(t_i) + h\Big(\sum_j w_j j\Big)v'(t_i)
+ \frac{h^2}{2}\Big(\sum_j w_j j^2\Big)v''(t_i) + O(h^3).
$$

Define the variance moments

$$
M_k := \sum_{j\in J} w_j\,j^k.
$$

Then, to $O(h^2)$,

$$
\sum_j w_j v_{i+j} = v_i + hM_1 v'(t_i) + \frac{h^2}{2}M_2 v''(t_i) + O(h^3),
$$

so the variance-leakage contribution is

$$
\Delta K_{i,\mathrm{var}} := \Big(\sum_j w_j v_{i+j}\Big) - v_i
= hM_1 v'(t_i) + \frac{h^2}{2}M_2 v''(t_i) + O(h^3).
$$

If the weights are symmetric ($w_{-j}=w_j$), then $M_1=0$ and the first nonzero term is $O(h^2)$.


### A3) Signal leakage and the $m_k$ moments

Write $\mu_{i+j}\approx \mu(t_i+jh)$ and Taylor expand:

$$
\mu(t_i+jh)=\mu(t_i)+jh\,\mu'(t_i)+\frac{(jh)^2}{2}\,\mu''(t_i)+O(h^3).
$$

Insert into $B_i=\sum_j c_j\mu_{i+j}$:

$$
B_i
= \Big(\sum_j c_j\Big)\mu(t_i)
+ h\Big(\sum_j c_j j\Big)\mu'(t_i)
+ \frac{h^2}{2}\Big(\sum_j c_j j^2\Big)\mu''(t_i) + O(h^3).
$$

Define the signal moments

$$
m_k := \sum_{j\in J} c_j\,j^k.
$$

Then

$$
B_i = m_0\mu(t_i) + h m_1\mu'(t_i) + \frac{h^2}{2}m_2\mu''(t_i) + O(h^3).
$$

The signal contribution to $\mathbb{E}[\widehat v_i\mid\mu]$ is $B_i^2/C$. To retain terms up to $O(h^2)$, write

$$
B_i = A_0 + hA_1 + h^2A_2 + O(h^3),
\quad
A_0=m_0\mu,\; A_1=m_1\mu',\; A_2=\frac{1}{2}m_2\mu''.
$$

Then

$$
B_i^2 = A_0^2 + 2hA_0A_1 + h^2(A_1^2 + 2A_0A_2) + O(h^3),
$$

so

$$
\frac{B_i^2}{C}
= \frac{m_0^2}{C}\mu^2
+ \frac{2h}{C}m_0m_1\mu\mu'
+ \frac{h^2}{C}\Big(m_1^2(\mu')^2 + m_0m_2\mu\mu''\Big)
+ O(h^3).
$$

For a difference/high-pass operator one typically enforces $m_0=0$ (annihilates constants), removing the $O(1)$ and $O(h)$ parts. If also symmetric, $m_1=0$, pushing the leading term in $B$ to $O(h^2)$ and therefore in $B^2/C$ to $O(h^4)$.


### A4) Combined expectation and error decomposition (iid case)

Combining A2 and A3:

$$
\mathbb{E}[\widehat v_i\mid\mu]
= v_i + hM_1 v'(t_i) + \frac{h^2}{2}M_2 v''(t_i) + \frac{B_i^2}{C} + O(h^3),
$$

hence

$$
\Delta K_i
= hM_1 v'(t_i) + \frac{h^2}{2}M_2 v''(t_i) + \frac{B_i^2}{C} + O(h^3).
$$


## Appendix B) Specialize to centered second difference

For $\Delta^2$: $J=\{-1,0,+1\}$, $(c_{-1},c_0,c_{+1})=(1,-2,1)$, $C=6$, $w=(1,4,1)/6$.

Signal moments:

$$
m_0 = 1-2+1 = 0,\qquad m_1 = (-1)\cdot 1 + 0\cdot(-2) + 1\cdot 1 = 0,\qquad m_2 = 1\cdot 1 + 0 + 1\cdot 1 = 2.
$$

So

$$
B_i = \frac{h^2}{2}m_2\mu''(t_i) + O(h^3) = h^2\mu''(t_i) + O(h^3),
\qquad
\frac{B_i^2}{C} = \frac{h^4}{6}(\mu''(t_i))^2 + O(h^5).
$$

Variance moments:

$$
M_1 = \sum_j w_j j = 0,
\qquad
M_2 = \sum_j w_j j^2 = \frac{1\cdot 1^2 + 4\cdot 0^2 + 1\cdot 1^2}{6} = \frac{1}{3}.
$$

So

$$
\sum_j w_j v_{i+j} = v_i + \frac{h^2}{2}\cdot\frac{1}{3}v''(t_i) + O(h^3)
= v_i + \frac{h^2}{6}v''(t_i) + O(h^3).
$$


## Appendix C) Weak correlation (sketch)

If $\epsilon_i=\sqrt{v_i}\,z_i$ and $\mathrm{Cov}(z_i,z_{i+\ell})=\rho(\ell)$, then

$$
\mathbb{E}[N_i^2\mid\mu] = \sum_{j,k} c_jc_k\,\mathrm{Cov}(\epsilon_{i+j},\epsilon_{i+k}).
$$

Keeping only $\ell=\pm1$ and approximating $\sqrt{v_{i+j}v_{i+k}}\approx v_i$ at leading order gives a correction proportional to $\rho(1)v_i$. For centered $\Delta^2$ this reduces to

$$
\Delta K_{i,\rho} \approx -\frac{4}{3}\,\rho(1)\,v_i
$$

plus smaller $O(h^2)$ terms from variation of $v$ across one step.
