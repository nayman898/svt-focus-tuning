# v045 settled idle cylinder-air filter trial

| Parameter | v042 | v045 |
| --- | --- | --- |
| ECM 44325 Cylair Use Idle Filter Coeff | Enabled | Disabled |

The active v042 file has the ordinary cylinder-air filter enabled and anticipation disabled. In warm idle captures, the best match between airflow per revolution and reported load was offset by 0.12-0.14 seconds. That includes acquisition latency, and the contribution of the extra filter is unmeasured. This parked trial isolates the idle-specific filter while retaining the primary filter. [Calibration and log audit](../reports/2026-11-25-settled-idle-calibration-audit.md)

Reopened in VCM Editor. Compared with exact v042. Only ECM 44325 and Notes differ. Reopened switch states and Notes were checked. The candidate is 251,613 bytes and SHA-256 is `CDC6E9D14ACB0821B92D3AF9B51955D8859F8E6D9F4559E2BD43A9A0789A7D3C`. Installation and on-car validation are pending. [Tune](v045-settled-idle-air-filter.hpt) [Parked test card](../docs/v045-regression-test.md) [v042 rollback](v042-idle-o2-revert-rev-catch.hpt)
