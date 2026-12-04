# Notes: decomposing surface-flux budget terms into flux and mixed layer depth contributions

Brainstorming notes (not yet implemented). The aim is to split online mixed-layer budget terms such as air-sea fluxes into contributions from surface flux variations and mixed layer depth (MLD) variations, while keeping the accuracy of the full online diagnostics. This is something the paper explicitly does not do.

## How the online surface terms are built

In MOM5 (`compute_budget_mld` in `ocean_tracer_diag.F90`), every `*_in_mld` diagnostic is computed at every time step. The MLD H(t) is recomputed, each 3D tendency is weighted by the fraction of each layer inside the mixed layer, summed and divided by H.

Surface fluxes (`swflx`, `lw_heat`, `sens_heat`, `evap_heat`, ...) are placed in layer 1 only. For a surface flux X the online term is therefore

    T = < X u >,   u = w1 / H  (= 1/H whenever H exceeds the top-layer thickness)

where < > is the time average over the diagnostic period (here, a day) and w1 is the fraction of layer 1 inside the mixed layer.

## Decomposition for non-penetrative fluxes (LW, sensible, latent, SW at the surface)

Define the climatology (subscript c) as a smoothed day-of-year mean of the instantaneous fields, so that X_c and u_c are effectively constant within a day. Then the climatology operation commutes with the daily average: a single quantity's climatology does not create cross terms with the daily averaging, because it varies slowly over a day.

Write X = X_c + X' and u = u_c + u', where the primes contain all deviations from climatology (daily-scale anomalies and sub-daily variability). Averaging the product over a day (overbar = daily mean):

    T = X_c u_c + X_c ubar' + u_c Xbar' + <X' u'>

The two linear terms need only daily means. The last term is the covariance of the full primed fields over the day.

The anomaly of T relative to its climatology (Xbar' and ubar' have zero climatological mean) is:

    T' = u_c Xbar'  +  X_c ubar'  +  ( <X'u'> - <X'u'>_c )

| Term | Meaning |
|---|---|
| u_c Xbar' | Flux anomaly acting on the climatological depth |
| X_c ubar' | Depth anomaly acting on the climatological flux |
| <X'u'> - <X'u'>_c | Anomaly of the flux-depth covariance (daily-scale and sub-daily co-variation, including the old "cross term" Xbar' ubar') |

The last term is a single nonlinear residual. It is not assumed small; it is diagnosed exactly:

    <X'u'> = T - X_c ubar - u_c Xbar + X_c u_c

Its inputs are the online T, the daily means Xbar and ubar, and their climatologies.

## What needs to be saved

- X (daily mean) and T are already saved (`ocean_daily.nc`, `*_in_mld` outputs).
- **New 2D diagnostic: ubar = <1/H>** (strictly <w1/H>). This is `compute_budget_mld` applied to a unit flux in layer 1. Using 1/<H> from the daily-mean `mld` instead introduces a Jensen bias that cannot be separated from the real covariance (and is what the current offline daily method effectively uses).
- Without any new output, R_X = T_X / Xbar (the flux-weighted mean 1/H) is exact but folds the covariance into the depth factor, and is ill-conditioned where Xbar ~ 0 (sensible heat, polar night).

## Caveats

- This works because surface heating has a prescribed vertical structure (layer 1). Advection, vertical mixing and eddy terms have dynamically determined profiles and would need 3D information.
- Entrainment is a residual and is already entirely a depth effect.
- Frazil, river, ice-melt/pme heat terms are not in the current offline daily approximation and matter in polar regions.

## Cheap test with existing output

Compute R_X = T_X / Xbar from the existing online daily output, and regress its anomalies on 1/Hbar' from the daily `mld`. The unexplained variance is a first estimate of how much the covariance term matters, at daily and monthly scale.

## Shortwave penetration

With `sw_frac_top = 0` (MOM5 default, not set in the ACCESS-OM2 025deg_jra55_iaf config) the full `swflx` S is applied in layer 1 and `sw_heat` only redistributes it downward. The online term is

    T_SWP = - < S phi(H) / H >

where phi(H) is the fraction of S that penetrates below depth H (linearly interpolated between layer interfaces for the partial cell). In the GFDL optics used by ACCESS-OM2 (`ocean_shortwave_gfdl`, `optics_manizza = .true.`, `read_chl = .true.`; written here in the Morel form),

    phi(z) = (1 - f_vis) exp(-z/(0.267 cos(theta))) + f_vis [V1 exp(-z/Z1) + V2 exp(-z/Z2)]

with V1, V2, Z1, Z2 functions of the (climatological, time-interpolated) chlorophyll, and z the actual grid depth (including the zstar sea-level undulation). For H of a few metres or more, phi(H) ~ f_vis Phi_vis(H; chl, zstar): the infrared part is absorbed in the top cell.

### Structure

Define k = phi(H)/H. Then T_SWP = - < S k >, the same structure as < X u >, with k in place of u. The same algebra applies (S = S_c + S', k = k_c + k'):

    T' = k_c Sbar' + S_c kbar' + ( <S'k'> - <S'k'>_c )     (overall sign absorbed)

Two differences from the non-penetrative case:

1. k is a nonlinear (convex) function of H, so k(Hbar) is biased relative to kbar = <k>. The bias is large because S and H both have strong diurnal cycles (H is shallowest when S peaks). kbar cannot be obtained from the daily-mean `mld`.
2. k also depends on chl and zstar (grid depths), so in principle the depth anomaly term kbar' mixes MLD changes with optics changes. Chl is climatological and zstar is a small sea-level effect, so both are expected to be negligible. f_vis does not contribute: `override_f_vis` is not set in `ocean_shortwave_gfdl_nml` in the config, so the code default `.true.` applies (f_vis = 0.57 everywhere) and cloud does not enter the absorption profile.

### What to save

- **kbar = < phi(H)/H >** (`compute_budget_mld` applied to the SW redistribution profile per unit `swflx`, evaluated when S > 0). This is the minimum new diagnostic.
- `swflx` (already saved). Nothing else is needed, since the profile is fixed by climatological chl and zstar.
- Alternative with no new output: the effective kernel k_S = T_SWP / Sbar (flux-weighted). Exact, ill-conditioned only where Sbar ~ 0 (where T_SWP ~ 0 too). The unweighted kbar is still needed for the S_c kbar' term.

## Summary: what is needed for the air-sea flux term

The full air-sea flux term is the sum of the non-penetrative fluxes (each of the form < X u >) and the SW penetration term (< S k >). With the existing online and daily 2D output, an exact split into flux, climatological/anomalous MLD and covariance contributions needs only **two new 2D (time-mean) online diagnostics**, both cheap and both calls to `compute_budget_mld` on a prescribed profile (no extra 3D output):

1. **ubar = < w1/H >**: `compute_budget_mld` of a unit flux in layer 1 (the mean inverse MLD, including the top-layer fraction). It serves every layer-1 flux (SW at the surface, LW, sensible, latent and any other layer-1 heat/mass flux).
2. **kbar = < phi(H)/H >**: `compute_budget_mld` of the SW redistribution profile per unit `swflx`, built directly from `sw_frac_zw` (not by dividing `sw_heat` by `swflx`, so it is defined at night and where S = 0).

Everything else is already saved: the daily-mean fluxes (`swflx`, `lw_heat`, `sens_heat`, `evap_heat`), the online terms (`swflx_in_mld` etc., `sw_heat_in_mld`) and `mld`. Since the profile is time-independent apart from chl and zstar, no `f_vis` or chl output is needed.

Offline, for each flux X with multiplier m (m = u for non-penetrative fluxes, m = k for SW penetration), with climatologies X_c, m_c taken from the daily-mean fields:

    T'  = m_c Xbar'  +  X_c mbar'  +  ( <X'm'> - <X'm'>_c )
    <X'm'> = T - X_c mbar - m_c Xbar + X_c m_c          (exact)

Checks and caveats:

- The third term is the full nonlinear flux-depth covariance. It is diagnosed exactly, not assumed small, and the first two terms can be compared with it.
- Frazil, river and pme/ice-melt heat terms need checking individually. Any that are applied in layer 1 only reuse `ubar`; frazil is a 3D term (applied where the temperature drops below freezing) and would need the treatment below.
- Terms are only exact for the budget definition used (instantaneous H with the top-cell fraction), which is the one the online diagnostics already use.

### Decomposing the other terms (advection etc.)

Splitting advection (and vertical mixing, eddy mixing) into contributions from C - C_H, **v** and H is not practical. The integrand is a product of 3D fields integrated over a region whose depth is set by H, so the split needs the covariance of C' and **v**' (and the H-dependent domain), i.e. high-frequency 3D output. Daily means are not enough (<Cv> != Cbar vbar), and daily 3D output over the climatology period is impractical.

A partial split is cheap. Every online term has the form T = < G(H) u >, with u = 1/H and G(H) = integral of the tendency from the surface to H (W/m^2). This is the same structure as the surface fluxes, with X = G, so the same algebra applies:

    T' = u_c Gbar' + G_c ubar' + ( <G'u'> - <G'u'>_c )

- u_c Gbar': anomalous column-integrated convergence acting on the climatological dilution (1/H).
- G_c ubar': anomalous dilution acting on the climatological convergence.
- The covariance term is again exact, as a residual.

New output: the un-normalised `compute_budget_mld` (sum of w_k A_k, without dividing by H) for each term group, as a 2D field. ubar is already needed above.

Limit: this separates only the explicit 1/H dilution. H also sets the integration depth, so Gbar' still contains an H effect, and cannot be split into C, **v** and H contributions without 3D information. Entrainment is a residual and is decomposed last, from the others.

Possible (untested) route to a full split: because the decomposition is nonlinear in the 3D fields it cannot be done from daily means offline, so it would have to be done online with the climatology known in advance. The climatological 3D fields (C, **v**; 365 or 12 fields, not 30 years) could be built from existing monthly-mean 3D output, then a re-run of the period of interest (from restarts) would diagnose the advection term with climatological fields substituted for one factor at a time. This needs a MOM5 code change and re-runs, and the substitution is non-trivial given the nonlinear advection scheme. Seems like it would be a big project...

## Side note: the current daily offline approach

`processing/offline/process_offline_daily_surfaceflux_sw_pen_year.sub` estimates the *daily offline* surface flux and SW penetration terms over the climatology period without needing 3D daily output of `sw_heat` (expensive to save). Its purpose is to compare budget anomalies from the daily offline method with those from the online method. The online results are already exact for this term (no climatology/anomaly decomposition of its components is made), so this is a separate issue from the decomposition above.

It reconstructs `sw_heat = g * swflx`, with g a monthly ratio (monthly `sw_heat`/`swflx`) interpolated to daily, binned using the daily-mean `mld` and monthly-mean `dzt`. Approximations:

- (a) daily-mean H in place of the within-day covariance of S, 1/H and phi(H). This is the offline-vs-online difference the comparison is designed to measure;
- (b) monthly-mean instead of actual layer thicknesses (zstar), expected to be small;
- (c) g is an S-weighted ratio of monthly means. The fractional profile depends only on slowly varying chl and zstar, so it is nearly constant within a month and this is expected to be small. g is set to 0 where |S| < 1e-10 and linearly interpolated between mid-month values;
- (d) frazil, river and pme/ice-melt heat terms are not included.
