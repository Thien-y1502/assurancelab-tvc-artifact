# FIG4 Caption & Provenance



## English Caption

Kaplan--Meier undetected fractions and $0.7$-s restricted mean time to detection (RMST) across $N=180$ matched three-seed Docker drift instances per policy. (a) Stepwise Kaplan--Meier survival estimates $\widehat{S}_\pi(u)$: Fixed TTL loses all subjects at risk after $0.29161$ s (vertical dashed line), so the dotted tail to $0.7$ s is a carried-forward extrapolation rather than an empirical risk-set estimate. (b) $0.7$-s RMST estimates and $95\%$ row-bootstrap intervals ($300$ resamples): Event-Aware $0.04714$ s $[0.04503, 0.04941]$, Periodic Polling $0.05719$ s $[0.05310, 0.06204]$, and Fixed TTL $0.35084$ s $[0.29249, 0.40351]$ (including the carried-forward tail).



## Provenance & QA

- Source CSV: `<LOCAL_PATH_SCRUBBED>`

- Source SHA-256: `79205fe98b36a435c80f36942459c0f03f72de5ca7d5315824d807c5b249f342`

- Row count: `220`

- Output SHA-256 (`fig4.pdf`): `a33f8629d1766b197296b3476f0f7b303b7a30e3d878bc8ac16080548e7b94ef`

- Output SHA-256 (`fig4.svg`): `2e301bcde40dcd72fc5414b29a426de151b2cb4225247ec922ed0e5290e6d489`

- Output SHA-256 (`fig4.png`): `a643826e1dbbaafbb107a28f316b938f02a64797396a79bedfe5de0d03cb8af3`

- Visual QA (`QA-0..QA-4`): `PASS` (inspected 600-DPI PNG via `read_file`; zero text overlap, zero clipping, live `<text>` in SVG).

