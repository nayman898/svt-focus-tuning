# SVT Focus tuning

Calibration history, diagnostic reviews, and scanner profiles for a modified
2004 Ford Focus SVT.

## Current state - 2026-11-25

- **Tested:** Owner-labeled v042 captures show repeated idle dips, including a 303 RPM trough and recovery after warm restart. The owner also reported an idle stall and clutch-related swings. [Log review](reports/2026-11-25-v042-idle-sweeps.md)
- **Candidate:** v045 tests the extra idle cylinder-air filter during settled warm idle. VCM Editor verified the saved file against v042. On-engine validation is pending. [Calibration audit](reports/2026-11-25-settled-idle-calibration-audit.md) [Revision note](tunes/v045-settled-idle-air-filter.md)
- **Hardware:** The owner reports a genuine Greddy BOV venting upstream of the MAF, water/meth off, and the SCG RPM wire disconnected.
- **Next test:** Record idle recovery with the car parked and accessories fixed. [Test card](docs/v045-regression-test.md)

The [revision catalog](tunes/revisions.json) records file identities, changes and verification. [Vehicle state](vehicle.json) distinguishes log labels, owner reports and ECU readbacks.

## Working references

- **Online calibration viewer:** [Focus SVT calibration reference](https://nayman898.github.io/svt-focus-tuning/)
  (deployed via GitHub Pages from `reports/calibration-inventory/index.html`).
- [Tune revision history](tunes/README.md) and [calibration reference](docs/calibration-reference.md).
- [Datalog workflow](docs/datalog-workflow.md), [operating profiles](profiles/operating-profiles.md),
  and [channel coverage](profiles/channel-coverage.md).
- [v021 complete calibration audit](reports/2026-11-02-v021-complete-calibration-audit.md).
- [Agent instructions](AGENTS.md) and [archived session notes](SESSION_HISTORY.md).

## Project layout

- [Historical lower-idle roadmap](docs/lower-idle-roadmap.md): previous 800-850 RPM goal, now deferred;
  warm idle, priority checks and staged target-only trials; startup-airflow
  proposal deferred as a separate experiment.
- [v003 timing review](reports/2026-10-26-v003-timing-review.md): how idle spark
  responds during RPM dips, temporary fan-path results and IMRC follow-up.
- [v002 idle review](reports/2026-10-26-v002-idle-review.md): first post-write
  comparison, temperature-matched idle statistics and the remaining load/AFR issues.
- [First idle review](reports/2026-10-26-idle-review.md): ECU RPM is recorded,
  high commanded idle, inactive closed-loop reporting, AFR variation, a voltage/RPM
  event, and missing-channel follow-up.
- [Clock and calibration review](reports/2026-10-26-clock-and-calibration-review.md):
  provisional six-second clock pairing, inspected idle/fuel settings, and a
  proposed idle-target test.
- [Device baseline](docs/device-baseline.md): verified software and hardware state.
- [First vehicle session](docs/first-connection.md): backup and initial log procedure.
- [Tuning plan](docs/tuning-plan.md): idle, cruise, SCG-1 boost control, then power.
- [Scanner setup](profiles/README.md): saved idle/cruise channels and layout,
  working Vehicle Defaults captured with live data confirmed; individual
  channels and layout mappings still need full saved-log validation.
- [Vehicle record](vehicle.json): vehicle details to confirm before tuning.
- `backups/`: original ECU reads, preserved without overwriting.
- `logs/`: scanner recordings and CSV exports.
- [Tune revisions](tunes/README.md): versioned HPT binaries, parent revisions,
  SHA-256 catalog, changes and test/flash status.
- `.local/`: private interface reports and vehicle identifiers.

Raw logs, working backups and private reports are ignored by Git. Numbered tune
binaries under `tunes/` are tracked at the owner's request in the private
[GitHub repository](https://github.com/nayman898/svt-focus-tuning).
The revision catalog records each file's SHA-256 hash and size; committing a
revision does not mean it has been flashed or validated.
