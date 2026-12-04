# Methods for hardening the ferry staggered DiD and computing abatement cost per tonne

Scope: municipality × year panel, 2016–2024 (9 years), ~177 municipalities; treatment = first year a ferry connection serving the municipality starts a contract tendered with a zero/low-emission requirement (cohorts 2017–2024, ~52–79 treated, absorbing); outcome = log passenger-ship CO2e from Kystverket's AIS model MarU; current TWFE ITT ≈ −0.27 log points with permutation inference (1,000 reassignments of the real event patterns).

Source-status convention: **[read]** = I opened the primary page or PDF (or the installed package source/docstring) and checked the claim there. **[snippet]** = the claim comes only from a search-engine summary or abstract snippet and was not checked in full text. Several Norwegian government, KS, Menon, TØI, ScienceDirect, Springer and Nature pages returned HTTP 403 or Cloudflare/login walls from this environment. Claims from those sources are marked [snippet].

Software note: on 2026-12-04 I installed packages into `/tmp/claude-0/s/850753382021/scratchpad/venv_methods` (Python 3.13). I read signatures and docstrings from the installed code. I ran smoke tests **only on the packages' bundled demo data** (pyfixest's `get_motherhood_event_study_data`, moderndid's `load_mpdta`), never on project data.

---

## 1. Which heterogeneity-robust staggered DiD estimators suit this panel, and which software implements them reliably today?

### Takeaway
With never-treated controls available but a short panel (9 years, only 1–3 pre-periods for the large 2017–2020 cohorts), the strongest primary specification is Callaway–Sant'Anna. Run it with never-treated controls and a universal base period for the event-study plot. Then report the BJS/Gardner imputation estimator as the efficiency-oriented companion: it also yields unit-level τ̂_it, which you sum to get tonnes abated. Add a stacked or LP-DiD robustness check with a trimmed, balanced event window, and dCDH if treatment is recoded as intensity (share of the municipality's connections under ZE contracts). In Python, use `moderndid` for CS, dCDH, ETWFE and HonestDiD, and `pyfixest` for did2s, the saturated Sun–Abraham model, LP-DiD and the wild cluster bootstrap. Cross-check in R with `did`, `did2s`, `fixest::sunab` and `DIDmultiplegtDYN`. Do not run a staggered permutation test through `pyfixest.ritest`.

### Cited Findings

**What is wrong with TWFE, and the general recommendation**
- In staggered designs, TWFE makes "forbidden comparisons" between already-treated units, so some treatment effects get negative weights. In extreme cases the estimand can have the wrong sign. The review recommends estimators that "explicitly specify the comparisons ... as well as the desired weights," and TWFE only "if you're confident in treatment effect homogeneity." — Roth, Sant'Anna, Bilinski & Poe, "What's Trending in Difference-in-Differences?" (arXiv v3, Jan 2023; Table 1 checklist) [read] — [arXiv:2201.01194](https://arxiv.org/abs/2201.01194)
- The same review says that in practice the heterogeneity-robust estimators "typically (although not always) produce similar answers." It calls the first-order consideration "an approach that makes clear what the target parameter is and which groups are being compared." — [Roth et al. 2023](https://arxiv.org/abs/2201.01194) [read]
- Dynamic TWFE leads and lags in staggered designs "may be contaminated by treatment effects at relative time r′ > 0" (Sun & Abraham), so a TWFE pre-trend test can reject even when parallel trends holds, or pass when it fails. — [Roth et al. 2023, §4.3](https://arxiv.org/abs/2201.01194) [read]

**Callaway–Sant'Anna (J. Econometrics 2021, 225(2):200–230; citation as listed in Roth et al. references [read])**
- ATT(g,t) compares each cohort's change since g−1 with either never-treated units only or all not-yet-treated units. If never-treated units are excluded from the comparison group, a weaker parallel-trends assumption that excludes them suffices. — [Roth et al. 2023, §3.3](https://arxiv.org/abs/2201.01194) [read]
- CS versus BJS: CS compares to the last pre-period, BJS to the average of all pre-periods. BJS is efficient under homoskedastic, serially uncorrelated errors but "imposes parallel trends for all groups and time periods." CS relies only on post-treatment parallel trends and "may be preferred ... where serial correlation is high or the researcher is concerned about the validity of parallel trends over longer time horizons." — [Roth et al. 2023](https://arxiv.org/abs/2201.01194) [read]
- R `did` 2.5.1, `att_gt(yname, tname, idname, gname, xformla=NULL, data, panel=TRUE, allow_unbalanced_panel=FALSE, control_group=c("nevertreated","notyettreated"), anticipation=0, weightsname=NULL, alp=0.05, bstrap=TRUE, cband=TRUE, biters=1000, clustervars=NULL, est_method="dr", base_period="varying", faster_mode=TRUE, ...)`. A "universal" base fixes the base at g − anticipation − 1. Post-treatment ATT(g,t) are identical under either base choice. — [did reference: att_gt](https://bcallaway11.github.io/did/reference/att_gt.html) [read]
- Default event-study plots from the new estimators "construct the pre-treatment coefficients asymmetrically from the post-treatment coefficients" and "may show a kink or jump at the time of treatment," so TWFE-style visual heuristics "should not be immediately applied." — Roth, "Interpreting Event-Studies from Recent Difference-in-Differences Methods" (arXiv 2401.12309, revised Jan 2026) [read abstract] — [arXiv](https://arxiv.org/abs/2401.12309)

**Borusyak–Jaravel–Spiess imputation (ReStud 2024, 91(6):3253–3285, doi:10.1093/restud/rdae007)**
- Journal citation — [EconPapers/RePEc listing](https://econpapers.repec.org/RePEc:oup:restud:v:91:y:2024:i:6:p:3253-3285.) [snippet]. Abstract — [arXiv:2108.12419](https://arxiv.org/abs/2108.12419) [read].
- BJS state that "the two-stage estimator of Gardner (2021) ... coincide[s] with the imputation estimator in our model for the specific class of estimands their papers consider." So `did2s` reproduces BJS point estimates, though its standard errors are computed differently. BJS also argue for separating pre-trend testing from estimation. They show that without never-treated units the fully dynamic path is not point-identified (their Proposition 1), and they propose conservative and leave-one-out variance estimators. — [BJS arXiv full text](https://arxiv.org/pdf/2108.12419) [read]

**Sun–Abraham (J. Econometrics 2021, 225(2):175–199) [citation read in Roth et al. references]**
- `fixest::sunab(cohort, period, ref.c=NULL, ref.p=-1, bin, bin.rel, bin.c, bin.p, att=FALSE, no_agg=FALSE)`. "By default the never treated cohorts are taken as reference and the always treated are excluded." Aggregate with `summary(res, agg="ATT")` or `agg="cohort"`. The docs are inconsistent about the never-treated cohort code (comment says 1000, table shows 10000), so code never-treated as a cohort value outside the observed periods. — [fixest sunab reference](https://lrberge.github.io/fixest/reference/sunab.html) [read]

**de Chaisemartin–D'Haultfœuille**
- AER 2020, 110(9):2964–2996 (heterogeneous effects in TWFE) [citation read in Roth et al. references]. In the staggered binary case, their estimator "corresponds with the Callaway and Sant'Anna estimator for ATT_0" using not-yet-treated controls. — [Roth et al. 2023](https://arxiv.org/abs/2201.01194) [read]
- "Difference-in-Differences Estimators of Intertemporal Treatment Effects" covers non-binary, non-absorbing and continuous treatments with dynamic effects. It is in press at the Review of Economics and Statistics (doi:10.1162/rest_a_01414). — [EconPapers HAL record](https://econpapers.repec.org/RePEc:hal:journl:hal-05446120) [snippet]; [arXiv:2007.04267](https://arxiv.org/abs/2007.04267) [snippet]
- R package `DIDmultiplegtDYN` 2.4.1 was published on CRAN 2026-12-01 and covers "binary, discrete, or continuous treatments." — [CRAN](https://cran.r-project.org/web/packages/DIDmultiplegtDYN/index.html) [read]

**Stacked DiD (Cengiz et al. QJE 2019, 134(3):1405–1454; Wing, Freedman & Hollingsworth NBER w32054, 2024)**
- The unweighted stacked regression "applies different implicit weights to treatment and control trends" and so does not identify an aggregate ATT. Corrective sample weights fix this. The target is the "trimmed aggregate ATT," θ_e = Σ_{a∈Ω} ATT(a,a+e)·N_a^D/N_Ω^D, where Ω excludes any adoption event whose ATT is not identified at every event time in the window. Code: github.com/hollina/stacked-did-weights. — [NBER w32054 PDF](https://www.nber.org/papers/w32054) [read]

**LP-DiD (Dube, Girardi, Jordà & Taylor; NBER w31184, published J. Applied Econometrics 2025, 40(7):741–758)**
- In the baseline variance-weighted version, the estimate "is numerically equivalent to the estimate from a stacked regression approach as implemented in Cengiz et al. (2019)." The reweighted version recovering an equally weighted ATT "is numerically equivalent to" Callaway–Sant'Anna. A version with a pre-mean base period "is very close to" BJS. Stata `lpdid` code is at github.com/danielegirardi/lpdid. — [NBER w31184](https://www.nber.org/papers/w31184) (landing page and PDF) [read]

**Python packages (versions and signatures verified 2026-12-04 from installed code)**
- PyPI latest releases: pyfixest 0.70.1 (uploaded 2026-12-03), moderndid 0.4.1 (2026-10-25), csdid 0.4.5 (2026-10-27), drdid 1.1.7, differences 0.3.0 (2026-04-12), did-imputation 0.1.0 (2026-06-17; single author, repo gmarinichev/did_imputation), wildboottest 0.3.2 (2024-09-01), diff-diff 4.1.0 (2026-11-27; not installed or tested). — PyPI JSON API, e.g. [pyfixest](https://pypi.org/pypi/pyfixest/json), [moderndid](https://pypi.org/pypi/moderndid/json), [did-imputation](https://pypi.org/pypi/did-imputation/json), [diff-diff](https://pypi.org/pypi/diff-diff/json) [read]
- **pyfixest 0.70.1** [read: installed docstrings and source]:
  - `pf.event_study(data, yname, idname, tname, gname, xfml=None, cluster=None, estimator='twfe'|'did2s'|'saturated', att=True)`. `gname` = first treated period, with 0 for never-treated. The docstring says `att` "Currently has no effect." The "twfe" and "did2s" estimators fit **static** models only; "saturated" is the Sun–Abraham cohort-interacted model, which exposes `.aggregate(agg='period', weighting='shares')`, `.iplot_aggregate()` and `.test_treatment_heterogeneity()`.
  - `pf.did2s(data, yname, first_stage="~ 0 | unit + year", second_stage="~ i(rel_year, ref=-1)", treatment, cluster, weights=None)`. Use this for a dynamic Gardner/BJS event study. Inference is fixed at estimation time.
  - `pf.lpdid(data, yname, idname, tname, gname, vcov=None, pre_window=None, post_window=None, never_treated=0, att=True, xfml=None)`. In the source, `reweight = False` is hard-coded, regressions are `Dy ~ treat_diff | year` on the clean-control sample, and the base period is t−1. So this is the **variance-weighted** LP-DiD (equivalent to Cengiz-type stacking), **not** the reweighted, equally weighted (CS-equivalent) version or the pre-mean-differenced version.
  - `Feols.wildboottest(reps, cluster=None, param=None, weights_type='rademacher', impose_null=True, bootstrap_type='11', seed=None, ...)` requires `pip install wildboottest`; I confirmed it runs on demo data.
  - `Feols.ritest(resampvar, cluster=None, reps=100, type='randomization-c'|'randomization-t', ...)` permutes the observed values of `resampvar`. With `cluster=` it "requires a treatment that is constant within each cluster." On the demo panel, a time-varying treatment raised `ValueError: 'treat' varies within clusters of 'unit'`. It therefore cannot permute adoption dates.
- **moderndid 0.4.1** [read: installed signatures and docstrings]:
  - `md.att_gt(data, yname, tname, idname, gname, xformla=None, weightsname=None, alpha=0.05, cband=True, boot=False, biters=1000, clustervars=None, est_method='dr', panel=True, allow_unbalanced_panel=False, control_group='nevertreated'|'notyettreated', anticipation=0, base_period='varying'|'universal', random_state=None, n_jobs=1)`
  - `md.aggte(MP, type='group'|'dynamic'|'simple'|'calendar', balance_e=None, min_e=-inf, max_e=inf, boot=None, biters=None, cband=None, clustervars=None, ...)`
  - `md.did_multiplegt(data, yname, tname, idname, dname, cluster=None, effects=1, placebo=0, normalized=False, effects_equal=False, trends_lin=False, trends_nonparam=None, continuous=0, only_never_switchers=False, same_switchers=False, boot=False, ...)`
  - `md.etwfe(data, yname, tname, gname, idname=None, xformla=None, cgroup='notyet'|'never', fe='vs', family=None|'gaussian'|'poisson'|'logit'|'probit', vcov=None, ...)` with `md.emfx(result, type='simple', post_only=True, window=None)`
  - `md.honest_did(event_study, event_time=0, sensitivity_type='smoothness'|'relative_magnitude', grid_points=None)`. It errors unless the event study used `base_period="universal"`. Requires `pip install 'moderndid[didhonest]'` (cvxpy, highspy).
  - Also `md.ddd(...)` and `md.ddd_mp(...)` (staggered triple-difference) and `md.cont_did`.
- csdid 0.4.5: `ATTgt(yname, tname, idname, gname, data, control_group=['nevertreated','notyettreated'], xformla=None, panel=True, allow_unbalanced_panel=False, clustervar=None, weights_name=None, anticipation=0, cband=False, biters=1000, alp=0.05, ...)` with methods `.fit()`, `.aggte()`. The default for `control_group` is a list, so pass a string explicitly. — installed package [read]
- differences 0.3.0: `ATTgt(data, cohort_column, dosage_column=None, base_period='varying', anticipation=0)`, `.fit(formula, est_method='reg'|'dr'|..., control_group='never_treated'|'not_yet_treated', cluster_var=None, boot_iterations=0, ...)`, `.aggregate('simple'|'cohort'|'event'|'time', ...)`. — installed package [read]
- did-imputation 0.1.0: `did_imputation(df, y, i, t, Ei, controls=[], fe=[], horizons=[], allhorizons=False, hbalance=False, pretrends=0, cluster='', leaveoneout=False, ...)`, a port of the Stata command's option names. — installed package [read]
- Own verification on public demo data (`mpdta`): `md.att_gt(..., control_group="notyettreated", est_method="reg")` dynamic estimates at e = 0, 1, 2 (−0.0189, −0.0536, −0.1363) exactly matched `md.did_multiplegt(..., effects=3)` horizons ℓ = 1, 2, 3. This confirms the stated CS/dCDH equivalence for binary absorbing treatment and shows that dCDH horizon ℓ=1 equals event time 0. [read: own run]

**R packages**
- `did2s(data, yname, first_stage, second_stage, treatment, cluster_var, weights=NULL, bootstrap=FALSE, n_bootstraps=250, return_bootstrap=FALSE, verbose=TRUE)` returns a fixest object. — [did2s reference](https://kylebutts.github.io/did2s/reference/did2s.html) [read]. Paper: Butts & Gardner, R Journal 14(3), 2022 — [RJ-2022-048](https://journal.r-project.org/articles/RJ-2022-048/RJ-2022-048.pdf) [snippet]
- Roth et al. Table 2 lists did/csdid (CS), did2s (Gardner, BJS, SA, CS, Roth–Sant'Anna), didimputation (BJS), DIDmultiplegt (dCDH), fixest (SA), stackedev (Cengiz), staggered (Roth–Sant'Anna, CS, SA). — [Roth et al. 2023](https://arxiv.org/abs/2201.01194) [read]

**Pitfalls**
- Anticipation: CS's `anticipation=k` shifts the base period to g−k−1. — [did att_gt docs](https://bcallaway11.github.io/did/reference/att_gt.html) [read]. BJS warn that fully dynamic specifications with all leads and lags fail to rule out anticipation, leaving the dynamic path unidentified. — [BJS](https://arxiv.org/pdf/2108.12419) [read]
- Logs with zeros: when Y can be 0, effects of log-like transforms depend on the outcome's units. No parameter is simultaneously an average of individual effects, unit-invariant and point-identified. Remedies include separate intensive/extensive margins (e.g., Lee bounds). — Chen & Roth, QJE 2024, 139(2):891–936 — [arXiv:2212.06080](https://www.arxiv.org/abs/2212.06080) [snippet]
- Parallel trends cannot hold for both levels and logs except in special cases, so the functional form needs justification. — [Roth et al. 2023, §4.1](https://arxiv.org/abs/2201.01194) [read]
- Wooldridge's nonlinear (Poisson QMLE, exponential mean) ETWFE identifies cohort × period ATTs under an index version of parallel trends. — Econometrics Journal 26(3):C31–C66, 2023 — [EconPapers](https://econpapers.repec.org/RePEc:oup:emjrnl:v:26:y:2023:i:3:p:c31-c66.) [snippet]. Implemented as `md.etwfe(..., family='poisson')` [read].
- Parallel-trends sensitivity: Rambachan & Roth, ReStud 2023, 90(5):2555–2591. R `HonestDiD` 0.2.8 (2026-04-12). — [EconPapers](https://econpapers.repec.org/RePEc:oup:restud:v:90:y:2023:i:5:p:2555-2591.) [snippet]

### Inferences
- **Event-time support is the binding constraint.** With data for 2016–2024, cohort 2017 has one pre-period and cohort 2024 has only e = 0. With `anticipation=1`, CS needs base g−2, so the 2017 cohort drops out. A balanced window (e.g., e ∈ [−2, 3] via `aggte(type="dynamic", balance_e=3, min_e=-2)` or a Wing-style trimmed set) keeps only cohorts 2018–2021. Report the headline ATT ("simple") **and** a balanced-window event study so that dynamic coefficients are not driven by changing cohort composition.
- **Choosing the comparison group.** With roughly 98–125 never-treated municipalities, never-treated controls are feasible and avoid contamination from anticipation among not-yet-treated units. That contamination is plausible: county tenders are awarded and new vessels built and delivered before contract start, so not-yet-treated municipalities may already be changing fleets. Use `control_group="nevertreated"` as primary and not-yet-treated as robustness. The caveat: never-treated municipalities may have structurally different passenger-ship traffic (no tendered ferry connection, or only cruise/coastal-express traffic). Restricting the sample to municipalities served by publicly tendered ferry connections makes the never-treated group more comparable.
- **Recommended estimator set.**
  - (a) CS, never-treated controls, `est_method="reg"` (without covariates DR equals reg), `base_period="universal"` for plots and HonestDiD, clustered multiplier bootstrap with uniform bands.
  - (b) BJS/Gardner via `pf.did2s` (dynamic) or `did_imputation`, plus R `didimputation` for BJS's own variance estimator.
  - (c) Sun–Abraham via `pf.event_study(estimator="saturated")`, cross-checked with `fixest::sunab`.
  - (d) Wing-weighted stacked DiD with a stated window, or `pf.lpdid`, noting that pyfixest's version is variance-weighted.
  - (e) dCDH `did_multiplegt` if treatment is recoded as intensity (share of the municipality's ferry departures or connections under ZE contracts) or allowed to switch.
  - Expect (a)–(c) to be close. If BJS differs from CS, that points to violations of parallel trends over longer horizons or serial correlation, as Roth et al. note.
- **Many early-treated units (2019–2020 waves).** Late horizons (e ≥ 4) are identified only from the 2017–2020 cohorts and, under not-yet-treated control, only from never-treated units once later cohorts switch. Report horizon-specific sample sizes; `did_multiplegt` prints switchers per horizon.
- **Log outcome.** If any municipality-year has zero passenger-ship CO2e (or near zero after full electrification), the −0.27 log effect depends on the zero handling. Report: (i) level ATT in tonnes, which is also needed for cost per tonne (section 5); (ii) Poisson ETWFE (`md.etwfe(family='poisson')`), which gives a proportional effect without dropping zeros; (iii) log ATT on the always-positive subsample, labelled as such.
- **Tonnes abated for the cost-per-tonne denominator.** The imputation estimator gives τ̂_it = Y_it − Ŷ_it(0) for each treated municipality-year. Summing these over treated observations gives total tonnes abated in the sample window, which is the natural denominator for cost per tonne. CS can give the same quantity as ATT(g,t) × N_g summed over (g,t).
- **SUTVA/spillovers (not sourced; domain inference).** Diesel vessels displaced from electrified connections are often redeployed. If they move to control municipalities, controls' emissions rise and the effect is overstated in magnitude. Track displaced vessels by IMO/MMSI in AIS, and run a robustness check that excludes control municipalities receiving redeployed vessels.
- **Boundary consistency (not sourced).** Norway's 2020 municipal mergers mean the 177-unit panel must use consistent boundaries across 2016–2024. Compositional change from mergers would otherwise look like treatment-correlated shocks.

### Gaps
- I could not open the dCDH ReStat page or the Chen–Roth and Wooldridge full texts (paywalls); their claims rest on abstracts or snippets.
- I did not test `diff-diff` 4.1.0 or the Stata/R implementations of Wing-weighted stacking. No Python package I checked implements Wing et al.'s corrective weights; they would need hand-coding from the paper or repo.
- The R `did2s` docs do not state whether its default SEs match BJS's conservative variance; check before reporting.

---

## 2. Randomisation/permutation inference for staggered adoption, and when the wild cluster bootstrap is preferable

### Takeaway
Permuting the real event patterns is the Fisher randomization test (FRT) under "random timing," and it is a sound design-based check. To be defensible it should:
- permute the adoption-date vector G across units (including never-treated), at the level where timing is actually assigned;
- use a **studentized**, heterogeneity-robust statistic (CS or imputation ATT divided by its SE) inside the loop, not the TWFE coefficient;
- use far more than 1,000 draws (≥ 9,999);
- be paired with CV3 and the restricted wild cluster (WCR) bootstrap, or for CS/BJS the clustered multiplier bootstrap.

With 52–79 treated out of ~177 municipalities, conventional cluster-robust inference is probably adequate if municipalities are the assignment unit. If timing is effectively set by county tender programmes (about 11–15 counties), few-cluster methods become essential.

### Cited Findings
- FRTs: "recompute this statistic under many permutations of the treatment assignment (at the cluster level)." They are exact under the sharp null if assignment is random, but the sharp null "may not be as economically interesting as the 'weak' null." "In settings with staggered treatment timing, it may be more plausible to assume that the timing of when a unit gets treated is as good as random; see Roth and Sant'Anna." — [Roth et al. 2023, §5.1](https://arxiv.org/abs/2201.01194) [read]
- Roth & Sant'Anna's random-timing assumption says "any permutation of the treatment timing vector is equally likely" (P(D=d) = Π_g N_g!/N!), which holds cohort sizes fixed. An FRT based on the **studentized** efficient estimator is "finite-sample exact under the sharp null of no treatment effects, and asymptotically valid for the weak null of no average effects" (following Wu & Ding 2021). Their simulations use 500 draws and the application 5,000. Software: R/Stata `staggered` (github.com/jonathandroth/staggered). They cover clustered and conditional random timing in §2.8. — Roth & Sant'Anna, "Efficient Estimation for Staggered Rollout Designs," arXiv 2102.01291 v7 (May 2023) [read]
- The design-based view (Rambachan & Roth) shows cluster-robust SEs are valid, possibly conservative, "if the clustering is done at the level at which treatment is independently determined." — [Roth et al. 2023, §5.2](https://arxiv.org/abs/2201.01194) [read]. Athey & Imbens, "Design-based Analysis in DiD Settings with Staggered Adoption," J. Econometrics 2022, 226(1):62–79 [citation read in Roth et al. references].
- MacKinnon, Nielsen & Webb's guide recommends the CV3 CRVE and "at least one variant of the restricted wild cluster (WCR) bootstrap (preferably with at least B = 9,999) almost all the time." With few treated clusters, WCR tends to **under**-reject, possibly with a bimodal bootstrap distribution, and "randomization inference can be attractive." "It seems to be widely believed that tests based on RI are always exact. This is not true" when treatment is not random or treated clusters differ systematically. "Homogeneity across clusters is more important for RI than for the WCR bootstrap." Their checklist asks for the number of clusters, cluster-size distribution, leverage, partial leverage and influence, and the effective number of clusters. — MacKinnon, Nielsen & Webb, "Cluster-Robust Inference: A Guide to Empirical Practice," arXiv 2205.03285 (accepted J. Econometrics) [read]
- RI on coefficients (RI-β) has strong power but "may perform poorly when the treated clusters are atypical." RI on t-statistics (RI-t) "typically performs better under the null," at some cost in power. — MacKinnon & Webb, J. Econometrics 2020, 218(2):435–450 — [EconPapers](https://econpapers.repec.org/RePEc:eee:econom:v:218:y:2020:i:2:p:435-450) / [IDEAS](https://ideas.repec.org/p/ags/quedwp/274681.html) [snippet]
- Canay, Santos & Shaikh show WCR reliability with few clusters "depends on imposing certain homogeneity conditions on treatment effects," which "are commonly violated when one uses TWFE regressions ... or when treatment effects are allowed to be heterogeneous." — [Roth et al. 2023, §5.1](https://arxiv.org/abs/2201.01194) [read]
- Tooling: pyfixest `wildboottest(weights_type='rademacher', impose_null=True, ...)` works for `feols` fits (TWFE/static did2s regressions). `ritest` cannot permute adoption dates because a time-varying treatment cannot be permuted at cluster level (error verified). — installed pyfixest 0.70.1 [read]. Use `md.att_gt(boot=True, biters=..., clustervars=[...])` for CS multiplier-bootstrap bands [read].

### Inferences
- **Implement the FRT as a custom loop:**
  1. Build the unit-level vector G (first ZE year, or ∞).
  2. Draw a permutation π of G across units, or within strata (county, or ferry-dependence tercile) if timing is plausibly random only conditionally. This is the "conditional random timing" extension in Roth & Sant'Anna §2.8.
  3. Rebuild D_it from G_π.
  4. Re-estimate the **same robust estimator** (CS or imputation) and store t = ATT/SE.
  5. Compute p = (1 + #{|t_π| ≥ |t_obs|})/(B + 1).
  - Report the p-value with its Monte Carlo SE, √(p(1−p)/B), which is ≈ 0.007 at p = 0.05 with B = 1,000. Use B ≥ 9,999, consistent with MNW's bootstrap advice.
  - Invert the test over a grid of constant effects τ0 (test Y − τ0·D) for an RI confidence interval. Note this assumes a constant additive effect in logs.
- **Assignment level.** If tender timing is set by counties (fylkeskommuner) and the same contract covers several municipalities, the municipality is not the independent assignment unit. Cluster SEs and permute at the contract or county level. With roughly 11 counties (2020–2023 structure) or 15 (from 2024), use WCR with Webb six-point weights (pyfixest `weights_type='webb'`). Treat RI as a robustness check, given MNW's warning that RI needs cluster homogeneity.
- **When to prefer the wild bootstrap over RI:** when the assignment mechanism is clearly non-random (counties chose which connections to tender first, plausibly those with newer quays or shorter crossings), or when treated clusters are atypical (large ferry municipalities). Both conditions undermine RI's exactness while WCR conditions on the actual assignment. RI is preferable when there are few treated clusters (G1 ≤ 6) and WCR looks suspiciously conservative.
- **Placebo-in-time.** Assign fake adoption dates 2–3 years before the true ones among eventually-treated units and estimate on the pre-period only. This is a complementary falsification test.

### Gaps
- I could not confirm Norway's exact county count by year from a source opened in this session, or which body set each connection's tender timing. The 11/15 county figures are background knowledge, not verified here.
- I did not open the MacKinnon–Webb 2020 full text, Wu & Ding 2021, or Athey & Imbens 2022.

---

## 3. Confounding from co-timed Enova and NOx-fund support

### Takeaway
Enova's infrastructure support (2016–2021) and the NOx Fund were built into the same county tenders. Treat the primary estimand as the effect of a **ZE-requirement tender bundle** (requirement plus available co-financing). Avoid controlling for grant receipt, which is a post-treatment "bad control." Use heterogeneity and timing contrasts (with vs without grants; tenders awarded before vs after Enova's infrastructure programme closed on 1 Oct 2021) as suggestive decompositions. Bound how much of the effect could be attributed to support. And add all public support to the cost side of cost per tonne.

### Cited Findings
- Enova ended its support for infrastructure for county and municipal public transport (ferries, passenger boats, buses), closing applications 1 October 2021. The programme launched in 2016 and paid out NOK 1,195 million in total. Rationale: "batterielektrifisering har etablert seg som en god løsning for null- og lavutslipp offentlige transporttjenester." — Enova press release, 25 June 2021, [NTB](https://kommunikasjon.ntb.no/pressemelding/17942128/enova-avvikler-stotten-til-infrastruktur-for-offentlige-transporttjenester?publisherId=17848299) [read]
- Hordaland received NOK 133.6 million from Enova for shore installations for low/zero-emission ferries in connection with its first tender round. County tender documents used models of **expected Enova and NOx-fund support** in their tender bases. A national ZE requirement for ferry tenders took effect 1 Jan 2025, with a NOK 50 million increase in county block grants in 2025. — search summaries of [regjeringen.no merkostnader PDF](https://cms12.regjeringen.no/contentassets/00f527e95d0c4dfd88db637f96ffe8b8/fylkeskommunale-fergesamband_merkostnader-for-lav--og-nullutslippslosninger.pdf), [DN](https://www.dn.no/enova/hordaland-fylkeskommune/nils-kristian-nakstad/dn-investor-les/enova-gir-133-millioner-til-klimavennlige-ferger/1-1-5577420), [regjeringen.no Menon report page](https://www.regjeringen.no/no/dokumenter/rapport-anslag-pa-fylkeskommunale-merkostnader-som-folge-av-nullutslippskrav-til-ferger/id3101067/) [snippet; host blocked or 403]
- TWFE with several treatments: each coefficient is a weighted effect of its own treatment plus a "contamination" weighted sum of the other treatments' effects, with weights summing to zero. The problem vanishes only if the other treatments' effects are homogeneous. Their robust alternative compares groups whose first treatment changes while the others stay unchanged, against controls whose treatments all stay unchanged. Weights are computable with `twowayfeweights`. — de Chaisemartin & D'Haultfœuille, J. Econometrics 2023, 236(2):105480 — [NBER w30564](https://www.nber.org/papers/w30564) [snippet]
- Covariates affected by treatment ("bad controls") should not be conditioned on. Time-varying covariates should be pre-treatment or time-invariant. — Caetano, Callaway et al., arXiv 2202.02903 and 2406.15288 [snippet]. Roth et al. likewise warn about "time-varying covariates W_it that can be affected by the treatment." — [Roth et al. 2023, §4.2](https://arxiv.org/abs/2201.01194) [read]
- A triple difference is a difference of two DiDs but "does not need two parallel trend assumptions." It needs one, namely that the bias is equal in both. — Olden & Møen, Econometrics Journal 2022, 25(3):531–553 — [IDEAS](https://ideas.repec.org/a/oup/emjrnl/v25y2022i3p531-553..html) [snippet]. Staggered DDD is implemented as `md.ddd_mp(...)` and `md.ddd(..., pname=...)` [read].
- Precedents with bundled instruments: about 70% of successful climate-policy interventions combined two or more policies, and effect sizes were often larger for mixes. — Stechemesser et al., Science 2024, 385(6711):884–892 — [INET Oxford](https://www.inet.ox.ac.uk/publications/climate-policies-that-achieved-major-emission-reductions-global-evidence-from-two-decades) [snippet]. In Norwegian EVs, Springel separates charging-station subsidies from purchase subsidies (station subsidies produced more than twice the EV purchases per dollar, 2010–2015, inverting at higher spending). — AEJ: Economic Policy 2021, 13(4):393–432 — [AEA](https://www.aeaweb.org/doi/10.1257/pol.20190131) [snippet]
- Parallel-trends sensitivity (bounding) is available through HonestDiD (`md.honest_did`). — [Rambachan & Roth](https://econpapers.repec.org/RePEc:oup:restud:v:90:y:2023:i:5:p:2555-2591.) [snippet]; moderndid docstring [read]

### Inferences
- **Primary estimand: "requirement-plus-support."** Grant availability was a designed complement in the tenders (expected support was priced into the tender basis), so the policy-relevant counterfactual for 2017–2024 is "no ZE requirement," not "ZE requirement without Enova." State this explicitly. It matches the Stechemesser framing of policy mixes.
- **Do not** add a time-varying "grant received" indicator to the DiD. Grants are awarded because of the ZE tender, so the indicator is a mediator and bad control. An acceptable covariate is a pre-period eligibility measure (e.g., the county's pre-2016 Enova application history) interacted with year, via `xformla` in CS.
- **Decomposition designs, suggestive only:**
  - (a) Heterogeneity by support: estimate CS group-specific ATTs separately for treated municipalities whose contracts did versus did not receive Enova infrastructure support (from Enova's project database or county records) and compare them. Report this as heterogeneity, not as the causal effect of grants, because receipt is selected.
  - (b) Timing contrast: compare cohorts whose tenders were awarded after the 1 Oct 2021 closure with earlier cohorts. Caveat: most 2022–2024 contract starts were probably awarded before Oct 2021, so use award dates, not start dates.
  - (c) DDD: within treated municipalities, compare connections with vs without grants, using untreated connections as the third difference. This is valid only under Olden–Møen's single equal-bias assumption, which is doubtful if grants targeted the easiest routes.
  - (d) Several-treatments dCDH: code "ZE requirement" and "Enova grant" as two treatments and use the dCDH several-treatments estimator, which compares units whose requirement status changes while grant status stays fixed. This is feasible only if enough switchers keep grant status constant.
- **Bounding.** Report the share of treated connections, and of total abatement (Σ τ̂_it), coming from grant-supported contracts. An upper bound on the "requirement-only" effect is the full bundle effect. A lower bound is the effect among non-grant contracts, if any exist.
- **Cost side.** Grants are public resource costs outside contract compensation, so cost per tonne must add Enova/NOx-fund payments to the counties' Δcompensation, or the public cost per tonne is understated.

### Gaps
- I could not access the regjeringen.no merkostnader PDF, the Menon reports, or any list of Enova ferry grants by connection (403/DNS blocks). A grant-by-connection dataset is needed and was not located.
- I found no ex-post econometric study that separates a procurement requirement from co-timed infrastructure grants in ferries or buses. Springel (EVs) and Stechemesser (mixes) are only analogues.
- NOx Fund support amounts per connection: not found.

---

## 4. Modelled (MarU) versus metered outcomes: validation and wording

### Takeaway
MarU's electric-vessel treatment is a **manually compiled list** with assumed electrification of 20–95% (95% for registry-"electric" vessels) and a battery installation year. A large part of the DiD effect on modelled CO2e is therefore mechanically encoded by the model's assumptions rather than measured. To harden the result:
- validate MarU against metered energy (operator fuel/bunker records required under contracts, charging-site electricity meters, Enova project reporting);
- decompose the modelled effect into AIS activity (energy demand) versus the electrification factor;
- vary the electrification factor in sensitivity runs;
- describe results as "AIS-modelled" or "estimated" emissions throughout.

EU MRV cannot be the benchmark for most ferries because of its 5,000 GT threshold.

### Cited Findings
- **MarU method (Kystverket, "Method description MarU," Rev. 0, 2024-11-08)**, read from the [Kystverket PDF](https://kystverket.no/contentassets/b89ed30e45a5488189612722f8239a1a/method-description-maru_rev.0.pdf/download) [read]:
  - "Currently, the ship registers do not present electrical vessels using battery as primary energy source in a good way ... Therefore, a list of battery electric passenger vessels has been put together manually ... For these vessels a degree of electrification has been assumed, varying from 20 % to 95 %." The list holds "degree of electrification, year of battery installation, and battery pack capacity," from NCA sources (Maritime Battery Forum, Fairplay, tilnull.no, Corvus Energy).
  - "The same assumption of 95 % degree of electrification has been utilised for vessels which have 'electric' as fuel type in the ship registers ... We have assumed 'distillate' as secondary fuel."
  - "For charging facilities serving e.g. ferry connections with battery electric ships exclusively, the degree of usage is set to 100 %." General shore-power use is a flat 10% factor.
  - Energy demand uses the propeller law: load factor = (SOG/service speed)³ × installed power × 0.85. This is "a simplified approach compared to the Fourth IMO GHG Study," with no draught, weather or fouling corrections. SFC varies with load as in IMO4. CO2 uses fuel-based emission factors. CO2e uses GWP100 values of CH4 = 28 and N2O = 265.
  - "The first version of MarU is largely a copy of the method used in the IMO's fourth greenhouse gas study ... the method is not adapted to smaller vessels, of which there are many along our coast."
  - "MarU currently uses the same dataset for ship register data and emission factors for the entire time series (2016-present)." A resistance-based rewrite is planned.
- The older Havbase statistics' metadata names the error sources as "manglende eller varierende AIS-dekning," with better data quality from 2013. — [Kystverket metadata PDF](https://www.kystverket.no/contentassets/456c82ae26df47d9b892c610e72f8493/metadata-om-statistikk-for-driftsutslipp-til-luft.pdf/download) [read]
- STEAM (the closest published analogue): "For a RoPax vessel, the predicted and reported values of annual fuel consumption agreed within an accuracy of 6%." — Jalkanen et al., ACP 9:9209–9223 (2009), doi:10.5194/acp-9-9209-2009 — [ACP](https://acp.copernicus.org/articles/9/9209/2009/) [read]. STEAM2 was evaluated "against available experimental data on engine power, fuel consumption and the composition-resolved emissions of PM." — Jalkanen et al., ACP 12:2641–2659 (2012) — [ACP](https://acp.copernicus.org/articles/12/2641/2012/acp-12-2641-2012.html) [read; no accuracy figures in the abstract]
- A comparison of STEAM with two LNG ships found AIS-based propulsion power "matched observations reasonably," but auxiliary demand on a large cruise vessel was "4 times higher ... than the model prediction." — [AGRIS record](https://agris.fao.org/search/zh/records/688787097fd4d06c32a913f5) [snippet; journal not confirmed]
- MRV-based validation practice aggregates AIS to ship-year EU voyages to match MRV's annual totals. Reported errors include median ~3% (semi-IQR 14%) for annual CO2 in one physics/ML hybrid study. — [search summary of ScienceDirect/arXiv items](https://arxiv.org/pdf/2610.01008) [snippet]
- EU MRV covers ships ≥ 5,000 GT, so most Norwegian car ferries fall outside it. From 2025 the scope expanded only to general cargo 400–5,000 GT and offshore ships ≥ 400 GT. — [EUR-Lex summary](https://eur-lex.europa.eu/EN/legal-content/summary/monitoring-reporting-and-verification-of-ships-emissions.html) and [EMSA](https://www.emsa.europa.eu/reducing-emissions/mrv-changes.html) [snippet]
- SSB counted 51 dedicated ferry charging installations on 37 ferry connections in August 2021 (the article's lead gives 15 → 36, 2019–2021, an internal inconsistency). It publishes counts but not electricity delivered per connection. — [SSB article, 19 Aug 2021](https://www.ssb.no/transport-og-reiseliv/sjotransport/artikler/okning-i-antall-ladestasjoner-for-ferjer-og-anlegg-for-landstrom) [read]
- Wording precedent in a Nature-family journal: "Global ship emissions were calculated using the Ship Traffic Emissions Assessment Model (STEAM) ... and 2015 AIS ship traffic." "Inventory uncertainties using the AIS data and bottom-up models are both reduced and more transparent than previous work." — Sofiev, Winebrake, Johansson et al., Nature Communications (2018), doi:10.1038/s41467-017-02774-9, PMC5802819 — [Europe PMC full text](https://europepmc.org/article/PMC/PMC5802819) [read]
- A 2026 ACP paper notes that ship technical databases are updated less often than AIS activity, and that this lag "remain[s] a source of error" through 2024. — [ACP 26:16373 (2026)](https://acp.copernicus.org/articles/26/16373/2026/) [snippet]

### Inferences
- **Mechanical-identity risk.** For a battery ferry entering MarU's list, modelled CO2e on that vessel's AIS activity falls by the assumed factor (e.g., 95%). A DiD on modelled emissions therefore largely estimates (assumed factor) × (share of the municipality's modelled passenger-ship emissions from swapped vessels). What is genuinely estimated is the timing and extent of fleet change and any change in AIS activity. Make this explicit by decomposing:
  - Δlog CO2e_it = Δlog E_it (AIS-derived energy demand, kWh) + Δlog(1 − electrified share_it) + Δlog EF_it.
  - Run the DiD separately on log energy demand (activity) and on the electrified share.
  - If the energy-demand DiD is close to 0, the whole effect comes from the model's electrification factor, and the paper should say so.
- **Validation protocol:**
  - (i) Obtain metered data at the connection-year level: diesel purchases or bunker notes reported by operators to counties (contracts typically require energy reporting), Enova project final reports, or charging-site meter readings from the grid operator.
  - (ii) Compare MarU fuel against metered fuel for diesel and hybrid vessels: ratio, MAPE and a Bland–Altman plot, by year.
  - (iii) Compare MarU's assumed electrified share against the metered kWh_el/(kWh_el + kWh_diesel) for battery vessels.
  - (iv) Re-estimate the DiD replacing MarU's 95% with the metered share, or with a band of 70–100%.
  - (v) Check that the battery "installation year" in MarU's list matches actual entry into service. A misdated list shifts the event timing mechanically.
- **Static register problem.** MarU uses one register snapshot for 2016–present, so re-engining, hybrid retrofits and vessel-specification changes other than the battery list are invisible. Effects therefore come only through the battery list and AIS activity. Check for treated connections where diesel vessels were replaced by newer, more efficient diesel or hybrid vessels: MarU would mis-attribute these via register data that is static over time.
- **Wording for a Nature-family manuscript:**
  - Write "modelled CO2e emissions (AIS-based, Kystverket MarU)" or "estimated emissions," never "measured" or "observed."
  - Report the outcome as an "intention-to-treat effect on modelled passenger-ship emissions."
  - Put in the Methods that the model assigns a fixed electrification factor to listed battery vessels, so part of the estimated reduction reflects that assumption.
  - Give the metered-validation statistics and the sensitivity range in the main text.
  - Use the Sofiev et al. phrasing pattern ("emissions were calculated using ... model and AIS traffic").

### Gaps
- I found no published validation of MarU against metered fuel or electricity. The method document contains no validation section.
- I found no public dataset of per-connection ferry energy use. Operator reporting to counties, and Enova reporting, are the likely sources but were not verified.
- I could not open the "2,000 Digital Ships" preprint or the ScienceDirect MRV-validation papers (403).

---

## 5. Abatement cost per tonne from contract compensation

### Takeaway
Follow Miljødirektoratet's M-1084 convention: cost per tonne = NPV at a 4% real rate of the incremental **social** cost over the measure's lifetime, divided by **undiscounted** total tCO2e abated. Report the older annuity-over-average-annual-abatement variant for comparability with Klimakur. Build incremental cost as a DiD on contract compensation, deflated by SSB's ferry cost index (with and without fuel), adjusted for service-scope changes, and with Enova and NOx-fund grants added. Propagate uncertainty jointly (cluster bootstrap or Monte Carlo over the cost and tonnes estimates and over discount rate, lifetime and electrification factor). Benchmark against Norway's carbon-price path and CO2 tax, the EU ETS price (2025 average €74/t), and the 2023 US EPA SC-CO2 ($190/t, 2020$, 2% near-term rate), noting that the US government withdrew the EPA figure as federal policy in 2025.

### Cited Findings
- **M-1084 (Miljødirektoratet, "Metodikk for tiltaksanalyser," updated April 2019)** [read], [PDF](https://www.miljodirektoratet.no/globalassets/publikasjoner/m1084/m1084.pdf):
  - Cost per tonne = "Netto nåverdi av samlet samfunnsøkonomisk kostnad fra basisår til tiltakets slutt / Summen av totale CO2-ekvivalenter redusert fra basisår til tiltakets slutt."
  - "Kalkulasjonsrenten bør som standard settes til 4 % i henhold til Finansdepartementets rundskriv R-109/2014."
  - "Utslippsreduksjonen neddiskonteres ikke."
  - "En negativ tiltakskostnad tolkes som at tiltaket er samfunnsøkonomisk lønnsomt."
  - The earlier convention divided annual cost (as an annuity) by average annual reduction. The update recommends the NPV/total-tonnes ratio and bases it on the measure's lifetime.
  - Example: "Investering i en elektrisk ferje kan f.eks. ha en levetid på omlag 30 år."
  - Costs of the policy instrument itself (tax-financing costs, administration) are excluded, so "Den samlete samfunnsøkonomiske kostnaden vil derfor som regel bli høyere enn tiltakskostnaden antyder."
  - Results bands: <500, 500–1,500 and >1,500 kr/tCO2e.
  - Present cost and abatement estimates separately alongside kr/t.
- Gillingham & Stock distinguish **static** costs (lifetime of a project, ignoring spillovers) from **dynamic** costs (including learning and innovation). Policies "expensive in a static sense can be inexpensive in a dynamic sense." — JEP 32(4):53–72 (2018) — [AEA](https://www.aeaweb.org/doi/10.1257/jep.32.4.53) [snippet]
- **Indexation and deflation:** SSB's "Kostnadsindeks for innenriks sjøfart" includes a **ferry** sub-index and a version **without fuel**, and "is primarily used by private and public transport companies to regulate long-term contracts." Reference Q4 2024 = 100. For Q2 2026: ferries with fuel 108.8 (+8.3% y/y), without fuel 104.3 (+2.7% y/y). Updated 23 Sep 2026; next release 17 Dec 2026. — [SSB](https://www.ssb.no/en/transport-og-reiseliv/sjotransport/statistikk/kostnadsindeks-for-innenriks-sjofart) [read]
- **Benchmarks:**
  - EU ETS: "The annual average price of EU emission allowances (EUAs) was EUR 74 per tonne of CO2-equivalent" in 2025, up 13% on 2024. — ESMA Carbon Markets Report 2026 (published July 2026) — [PDF](https://www.esma.europa.eu/sites/default/files/2026-07/ESMA50-481369926-34622_Carbon_markets_report_2026.pdf) [read]
  - US EPA (Nov 2023) SC-CO2 for 2020 emissions: $120 / $190 / $340 per tCO2 at 2.5% / 2.0% / 1.5% near-term Ramsey rates (2020$). For 2030 emissions: $140 / $230 / $380. — [EPA SC-GHG 2023 report](https://www.epa.gov/system/files/documents/2023-12/epa_scghg_2023_report_final.pdf) [read]
  - OMB memo M-25-27 (May 5, 2025): EO 14154 "disbanded the Interagency Working Group ... and withdrew any guidance"; "it is no longer Federal government policy to maintain a uniform estimate of the monetized impacts of greenhouse gas emissions." — [White House PDF](https://www.whitehouse.gov/wp-content/uploads/2025/02/M-25-27-Guidance-Implementing-Section-6-of-Executive-Order-14154-Entitled-Unleashing-American-Energy.pdf) [read]
  - Norwegian guidance: the Finance Ministry (R-109/21) publishes annual carbon-price paths. The principle is the shadow price of meeting targets (Hagen committee, NOU 2012:16), not damage-based SCC. After 2030 the path is based on IEA's APS scenario and is "much lower" than 1.5°C-consistent global prices; Rosendahl & Wangsness's 18 vetted scenarios have a 2050 median of €1,203/tCO2e (range 389–3,078, €2022). — Rosendahl, NMBU slides, 24 Nov 2025 — [PDF](https://files.nettsteder.regjeringen.no/wpuploads01/sites/599/2025/11/2025-1-1-1-Karbonprisbaner-i-samfunnsokonomiske-analyser-Knut-Einar-Rosendahl.pdf) [read]
  - For non-ETS emissions the path started from the general CO2-tax rate, planned to reach NOK 2,000/t in 2030 (2020 prices). — [regjeringen.no carbon-price pages](https://www.regjeringen.no/no/tema/okonomi-og-budsjett/statlig-okonomistyring/hvordan-ta-hensyn-til-klimagassutslipp-i-samfunnsokonomiske-analyser/id2863676/) [snippet]. A ZERO memo cites a 2024 standard path of NOK 1,066/t for 2030. — [ZERO](https://zero.no/wp-content/uploads/2024/06/Sensitivitet-karbondifferanser-og-kvotepris.docx-1.pdf) [snippet]
  - 2026 mineral-oil CO2-tax rates: general NOK 4.42/litre; domestic quota-liable shipping NOK 2.15/litre (with a temporary reduction in 2026); the 2027 proposal raises the general rate to NOK 5.13/litre. — [Skatteetaten](https://www.skatteetaten.no/nn/bedrift-og-organisasjon/avgifter/saravgifter/om/mineralske-produkter/?pageid=5764) and [regjeringen.no avgiftssatser 2027](https://www.regjeringen.no/no/tema/okonomi-og-budsjett/skatter-og-avgifter/avgiftssatser-2027/id3173439/) [snippet; inconsistent effective dates on the source page]
- **Published ferry and passenger-vessel abatement costs:**
  - Battery-electric high-speed passenger vessels: 3,000–18,000 NOK/t, above the 2,000 NOK/t 2030 benchmark. Miljødirektoratet's figures for such vessels are 500–1,500 NOK/t. — Havre, Lien, Ness, Fagerholt & Rødseth, Transportation Research Part D 113:103495 (2022), doi:10.1016/j.trd.2022.103495 [Crossref metadata read; numbers snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1361920922003212)
  - Electrifying existing high-speed routes: €200–1,600/tCO2, above the Norwegian reference of €175/t in 2030. — Rødseth & Fagerholt, Baltic Rim Economies 3/2024 — [Centrum Balticum](https://www.centrumbalticum.org/en/publications/baltic_rim_economies/baltic_rim_economies_3_2024_-_sustainable_maritime_industry/kenneth_lovold_rodseth_kjetil_fagerholt_planning_of_zero_emission_ferry_services) [snippet; page fetched did not show the article]
  - Battery-electric ferries (LCA plus life-cycle costing): carbon abatement cost "around 100€/tCO2eq." A lower interest rate on capital pushes it below zero. — Kanchiralla et al., Applied Energy 396:126274 (2025) — [Chalmers record](https://research.chalmers.se/en/publication/547012) [read abstract]
  - "We estimate the weighted average abatement cost in the Nordics to be –103 €/tCO2" for scaling electric ferries to all suitable connections. — Sitra, Green to Scale — [Sitra archive](https://arkisto.sitra.fi/en/cases/electric-ferries-sognefjord/) [read; method not described]
  - Menon for KS (2023): net extra costs for ZE ferries of about 5,000 kr/tCO2. Menon for the Ministry (21 May 2025), mainly based on county-supplied cost information: ~NOK 690 million/year in extra county costs, and an accumulated NOK 66–139 million in another document. — [KS PDF](https://www.ks.no/contentassets/f3a26f59dd3f450ab0b81d3ddd3860f8/Merkostnader-utslippsfrie-ferger-hurtigbater-Menon-2023.PDF), [Menon project page](https://menon.no/prosjekter/anslag-pa-fylkeskommunale-merkostnader-som-folge-av-nullutslippskrav-til-ferger), [Storting doc](https://www.stortinget.no/globalassets/pdf/innstillinger/stortinget/2024-2025/inns-202425-532s-vedlegg.pdf) [snippet; all 403 here; the 66–139 vs 690 figures are not reconciled]
- **Buses:** I found no peer-reviewed per-tonne estimate for battery-electric buses. MIT CEEPR WP 2026-15 / ZEW DP 26-011 models convex abatement-cost curves for urban bus fleets, finding that mandating minimum direct emissions raises levelized cost per mile by ~2.4%. — [ZEW](https://www.zew.de/fileadmin/FTP/dp/dp26011.pdf) [snippet]

### Inferences
- **Recommended computation, per treated contract c:**
  - (1) Δcomp_ct = real annual compensation under the ZE contract minus counterfactual compensation, deflated with SSB's ferry cost index. Use the **fuel-free** sub-index for ZE contracts and the with-fuel index for diesel baselines, matching each contract's own indexation clause.
  - Estimate the counterfactual by a **cost DiD**, compensation per unit of service (e.g., per vessel-km, per PBE-capacity-km, or per departure), comparing:
    - re-tendered connections with a ZE requirement against connections re-tendered in the same years without one (pre-2025), or
    - same-connection pre/post with hedonic controls for capacity, frequency, route length and contract length.
  - This addresses "inflation versus scope versus requirement": inflation through the index, scope through per-unit normalisation and hedonics, and the requirement through the DiD.
  - (2) Add public resource costs outside compensation: Enova and NOx-fund grants, county-funded quay and charging investments, and grid connection.
  - (3) For **social** cost, remove transfers: CO2 and NOx taxes avoided are not social savings (they are fiscal). Count energy at resource cost (electricity at market price, diesel excluding taxes).
  - (4) NPV at 4% real (M-1084, R-109), over the contract life and, as sensitivity, the vessel life (~30 years per M-1084), with residual values.
  - (5) Denominator = undiscounted Σ tonnes abated over the same horizon. In-sample tonnes come from Σ τ̂_it (section 1). Out-of-sample years need an explicit projection: constant τ, or decay to the 2025 national-mandate counterfactual.
  - Also report the annuity version: annuity of NPV ÷ mean annual abatement.
- **Fiscal versus social.** Report both a **fiscal (county) cost per tonne**, comparable to the Menon/KS ~5,000 kr/t figures, and a **social** cost per tonne (M-1084), comparable to carbon-price benchmarks. Mixing them is a common error.
- **Uncertainty.**
  - Cost per tonne is a ratio, so use a joint nonparametric bootstrap over clusters (contracts or counties) that re-estimates both the cost DiD and the emissions DiD in each draw. Alternatively use Fieller or delta-method intervals.
  - Report percentile intervals. Warn when the tonnes CI approaches 0, where the ratio is unstable.
  - Layer a Monte Carlo over discount rate (2–6%), lifetime (contract term to 30 years), MarU electrification factor (70–100%, from section 4), and grid emission factor (Norwegian production mix versus a European marginal factor).
  - Present a tornado chart.
- **Benchmarks to show:**
  - the Finance Ministry carbon-price path for the analysis year (download the spreadsheet; not verified here);
  - the CO2-tax rate converted to NOK/t: about NOK 1,660/t for the 2026 general rate, using ≈2.66 kg CO2 per litre of diesel (my own arithmetic; the factor is not sourced here);
  - EU ETS 2025 average €74/t;
  - EPA 2023 SC-CO2 of $190/t (2% rate, 2020 emissions), labelled as no longer US federal policy.
  - Include the static-versus-dynamic caveat (Gillingham–Stock): early ferry tenders may have bought learning that lowered later costs.

### Gaps
- R-109/21's current discount rate: M-1084 cites 4% under R-109/2014. I could not open R-109/21 (regjeringen.no blocked), so its continued 4% real rate for the first 40 years is unverified here.
- The Menon 2023 and 2025 reports and Havre et al.'s full text were not accessible. Treat their figures as [snippet] until checked.
- Per-contract compensation data: not located in this session (Doffin/county records needed).
- Current Finance Ministry carbon-price path numbers for 2025/2026: not retrieved (403).

---

## 6. Combining heterogeneous policy cases into one common quantity (ex-ante slack or stringency gap) and presenting a cross-instrument atlas

### Takeaway
There are precedents for mapping heterogeneous instruments onto a common scale: CAPMF's 0–10 stringency normalisation, the OECD EPS index, and the Stechemesser et al. break-detection analysis of 1,500 policies built on CAPMF. Meta-analysis of ex-post evaluations (Döbbeling-Hildebrandt et al.) shows how to pool effect sizes. For an "ex-ante slack" atlas:
- define slack with an explicit formula and a pre-registered codebook;
- have two independent coders code every cell blind;
- report Krippendorff's α per field with bootstrap CIs before adjudication (α ≥ 0.80 reliable, 0.667–0.80 tentative);
- show cell-level uncertainty;
- keep the atlas descriptive unless a meta-regression with case-level effect sizes and SEs is feasible.

### Cited Findings
- Stechemesser et al. evaluated 1,500 climate policies (1998–2022, 41 countries) using indicator-saturation break detection on sector emissions. They identified 63 successful interventions with total reductions of ~0.6–1.8 GtCO2. Policy data came from OECD CAPMF. — Science 385(6711):884–892 (2024), doi:10.1126/science.adl6547 — [INET Oxford](https://www.inet.ox.ac.uk/publications/climate-policies-that-achieved-major-emission-reductions-global-evidence-from-two-decades) [snippet]
- Their replication README describes a pipeline that:
  - "codes policy adoptions and tightenings" from raw OECD CAPMF data (July 2023 pre-release);
  - "Matches breaks in each sector and country to policies that plausibly caused the break based on a confidence interval (statistical, 2-year, 3-year)";
  - runs robustness checks: continent-year fixed effects, Cinelli et al. (2020) sensitivity, leave-one-out, forward causal step-shift, and synthetic control via `gsynth`.
  - — [Zenodo README](https://zenodo.org/records/12773811/files/README.txt?download=1) [read]
- CAPMF normalises policy stringency "from 0 (not adopted) over 1 (low stringency) to 10 (high stringency)" and aggregates across instrument types and sectors. Editions differ: the 2022 WP (No. 203) had 128 variables, 56 instruments and 52 countries; the ERE 2024 version 130 variables; the 2026 edition 86 policies from 288 variables (1990–2025). OECD says results should be read "in a descriptive rather than a prescriptive way." — Nachtigall et al. — [OECD Climate Action Monitor 2026](https://www.oecd.org/en/publications/the-climate-action-monitor-2026_8f3c692e-en/full-report/component-10.html), [ERE 2024](https://link.springer.com/10.1007/s10640-023-00821-2) [snippet]
- OECD EPS (update 2022): 40 countries, 13 instruments, 1990–2020, with market-based, non-market-based and technology-support sub-indices. — Kruse, Dechezleprêtre, Saffar & Robert, OECD Economics WP 1703 — [OECD](https://www.oecd.org/en/publications/measuring-environmental-policy-stringency-in-oecd-countries_90ab82e8-en.html) [snippet]
- Döbbeling-Hildebrandt et al. screened 16,748 studies with machine-learning assistance, found 80 ex-post evaluations, and analysed 483 effect sizes on 21 carbon-pricing schemes. Significant reductions ranged from −5% to −21% (−4% to −15% after publication-bias correction). — Nature Communications 15:4147 (2024) — [PIK/Nature PDF](https://www.nature.com/articles/s41467-024-48512-w.pdf) [snippet]
- Inter-rater reliability: Krippendorff's α works with any number of coders, any level of measurement and missing data. Hayes & Krippendorff propose it "as the standard reliability measure." — Communication Methods and Measures 1(1):77–89 (2007) — [T&F](https://www.tandfonline.com/doi/10.1080/19312450709336664) [snippet]
- Interpretation following Krippendorff: α ≥ 0.80 "satisfactory"; 0.67–0.79 "the lower bound for tentative conclusions"; < 0.67 poor. Tools include R `irr`, R `icr` (bootstrap), KALPHA for SPSS/SAS (bootstrap), and Stata packages. — Marzi et al., "K-Alpha Calculator," MethodsX 2024 (PMC11636850) — [Europe PMC full text](https://europepmc.org/article/PMC/PMC11636850) [read]. A 2026 MethodsX comment and reply flag a ratio-scale computation issue in K-Alpha v2.0. — [Europe PMC search results](https://europepmc.org/article/PMC/PMC13742126) [snippet]
- Python: `krippendorff.alpha(reliability_data=None, value_counts=None, value_domain=None, level_of_measurement='interval'|'nominal'|'ordinal'|'ratio')`. — installed `krippendorff` package [read]

### Inferences
- **Define the common quantity explicitly.** For example, ex-ante slack_c = (required level_c − counterfactual expected level_c) / (counterfactual expected level_c), where the counterfactual is the market or ex-ante trajectory at the time of adoption. Code it on a signed interval scale: negative means the requirement binds. Also code a nominal "binding / non-binding / unclear" field.
- **Document provenance per cell:** the source of the counterfactual (pre-period trend, a regulator's own impact assessment, market share at adoption), and a confidence grade (A/B/C).
- **Double coding.** Two coders work independently from the same source packet, blind to each other and to outcome estimates.
  - Report α per field: interval or ratio for the slack value, nominal for the binding category, ordinal for the confidence grade.
  - Report bootstrap 95% CIs (e.g., 1,000+ resamples of cells).
  - Report pre-adjudication α as the headline. Document adjudication rules, and publish both coders' raw codes.
  - With only 25–30 cells, α's CI will be wide, so report it rather than only the point value.
  - Run a sensitivity analysis showing the atlas conclusions under each coder's codes separately.
- **Presentation.** Show a dot-and-interval plot of slack by instrument, grouped by instrument type and colour-coded by whether a delivered-outcome effect estimate exists. Overlay the effect estimate with its CI where available. Adopt CAPMF's "descriptive rather than prescriptive" caveat. A meta-regression of effect size on slack should use only cells with comparable outcome metrics and SEs (random effects with cluster-robust variance for multiple estimates per case). With so few cells, frame it as exploratory.
- **Linking to the ferry case.** The ferry case contributes one cell with a well-identified effect (the bundle ATT) and a cost per tonne. The atlas should not imply that its slack-effect relationship generalises without further cells that have identified effects.

### Gaps
- I could not open the Stechemesser full text (login wall), the CAPMF methodology paper (Springer/OECD 403), or the Hayes–Krippendorff PDF (403). CAPMF's exact 0–10 thresholds are unverified.
- I found no precedent that specifically codes "ex-ante slack" of procurement requirements across instruments. The closest analogues are the stringency indices (CAPMF/EPS) and policy-break matching (Stechemesser).
- I did not search for a robust-variance meta-regression reference (Hedges–Tipton–Jackson). That recommendation is unsourced here.
