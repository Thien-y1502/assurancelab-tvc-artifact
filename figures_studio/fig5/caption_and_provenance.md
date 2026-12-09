# FIG5 Caption & Provenance



## English Caption

Paired Event-Aware versus Periodic Polling stale exposure distribution across $N=180$ matched three-seed Docker drift instances. (a) Sorted paired differences $D_i = X_{i,e} - X_{i,p}$: Event-Aware is shorter in $98/180$ pairs and tied in $14/180$ pairs (mean $-0.00583$ s), while Periodic Polling is strictly earlier in $68/180$ pairs, confirming empirical non-dominance. (b) Empirical cumulative distributions of horizon-truncated stale exposure $X^{\mathrm{exp}}_\pi$ across Event-Aware (mean $0.04536$ s), Periodic Polling ($0.05119$ s), and Fixed TTL ($0.12341$ s).



## Provenance & QA

- Source CSV: `<LOCAL_PATH_SCRUBBED>`

- Source SHA-256: `ad16d47646a5246cf26c8fdaa72da2c7bb4029f4a26591aef8060f0254c408a5`

- Row count: `180`

- Output SHA-256 (`fig5.pdf`): `5dad617a754e799212809cc93d4972b6f5222933832b9dfde019f1a51fe32557`

- Output SHA-256 (`fig5.svg`): `ec20f920c9dcaa3b11c1b70d76ee01e65e5b0d26f1186c394112a87ae937360c`

- Output SHA-256 (`fig5.png`): `05f7dd6e638870bc9fcd524fbd0de2e75d1a9f94b668011d31a1a5dff4e35f9f`

- Visual QA (`QA-0..QA-4`): `PASS` (inspected 600-DPI PNG via `read_file`; zero text overlap, zero clipping, live `<text>` in SVG).

