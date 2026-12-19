# Preserved log coverage for the stability roadmap

[November 25 v042 idle and sweeps](2026-11-25-v042-idle-sweeps.md) documents
the cabin blower step, persistent idle dips and two successful hot rev catches.

[November 22 v039 ProLink drive](2026-11-22-v039-drive-prolink-review.md)
preserves VCM data from a drive the owner reports felt good. RPM recovered
after several brief dips, with no recorded stall. AFR shows an extended
rich-endpoint episode and expected lean-endpoint readings during fuel cut.
The new transform's agreement with serial lambda is unresolved for this run.

[November 22 v039 paired wideband comparison](2026-11-22-v039-wideband-correlation.md)
documents 48 seconds of VCM idle data and 606 valid SCG readings. Time alignment
still leaves the VCM analog conversion about 0.29 AFR higher. The owner reports
recurring pressure sensor and pump voltage CELs. Exact DTCs and freeze frames
are pending. The short idle capture does not validate the warm-restart trial.

## November 22, 2026: v038 cold start/idle and warm-restart stall

Two new independent VCM captures are preserved under
`logs/2026-11-22-v038-crank-idle/` and `logs/2026-11-22-v038-rev-stall/`.
Owner confirms v038 and genuine Greddy atmospheric BOV upstream of MAF;
the stall occurred shortly after a warm restart. The first log has a 6.94-V
module-voltage startup minimum and repeated later idle dips; the second
records a failed catch from a 3,882.75-RPM peak to zero RPM. No paired measured
AFR file was received. STFT export validity is unresolved, and the stall
capture has STFT entirely blank. Temperature-matched v025 comparison shows
similar mean RPM but greater excursion/error in the new idle recording.
See the [combined review](2026-11-22-v038-crank-idle-stall-review.md).
This is a failure review and inherited-setting audit, not a new accepted tune
or a demonstrated dashpot-only diagnosis. All older coverage claims below
remain dated evidence, not validation of current warm-start recovery.

Every preserved vehicle-session folder was inventoried. Recognized VCM CSVs were read for headers, row counts, time ranges and missing fields. Existing detailed reviews supply interpretation of older LogWorks/native recordings; this is not a claim to have independently re-decoded every HPL/LOG binary. Derived CSVs and duplicate copies are not treated as additional independent runs.

| Session folder | Native files | CSV files | Recognized VCM exports |
| --- | ---: | ---: | ---: |
| `2026-10-26-idle-01` | 2 | 3 | 1 |
| `2026-10-26-v002-idle-01` | 2 | 3 | 1 |
| `2026-10-26-v003-idle-01` | 2 | 3 | 1 |
| `2026-10-26-v004-channel-test-01` | 1 | 1 | 1 |
| `2026-10-26-v004-idle-01` | 2 | 2 | 1 |
| `2026-10-26-v004-idle-02` | 1 | 1 | 1 |
| `2026-10-26-v005-closed-loop-01` | 2 | 4 | 1 |
| `2026-10-26-v005-closed-loop-02` | 2 | 3 | 1 |
| `2026-10-26-v005-fuel-recovery-01` | 2 | 2 | 1 |
| `2026-10-26-v005-koeo-channel-check` | 1 | 1 | 1 |
| `2026-10-26-v005-load-step-01` | 2 | 3 | 1 |
| `2026-10-26-v005-startup-01` | 1 | 1 | 1 |
| `2026-10-27-900-load-01` | 2 | 3 | 1 |
| `2026-10-27-v006-paired-idle-01` | 2 | 3 | 1 |
| `2026-10-27-v006-post-repair-01` | 2 | 3 | 1 |
| `2026-10-27-v006-startup-blower-01` | 2 | 3 | 1 |
| `2026-10-27-v007-idle-01` | 2 | 3 | 1 |
| `2026-10-27-v008-idle-01` | 2 | 3 | 1 |
| `2026-10-27-v009-drive-01` | 2 | 4 | 1 |
| `2026-10-27-v009-hot-restart-01` | 2 | 3 | 1 |
| `2026-10-27-v009-idle-dips-01` | 2 | 3 | 1 |
| `2026-10-27-v009-repeat-idle-01` | 2 | 3 | 1 |
| `2026-10-27-v010-drive-01` | 2 | 3 | 1 |
| `2026-10-27-v010-idle-01` | 2 | 2 | 1 |
| `2026-10-28-v012-fan-01` | 2 | 3 | 1 |

Native count includes HPL, LOG and SQLite; multiple files can be copies or separate segments. This table is coverage, not a pooled performance ranking. Hardware state, tune identity, temperatures, loads and clock alignment must stay attached to each recording.

The private inventory includes export hashes, row counts, time ranges and missing columns. The [roadmap](../docs/stability-and-drivability-roadmap.md) links the relevant detailed reviews.
# Subsequent intake: 09:34 on 2026-10-28

One additional session, `paired-20261028-093440-0223fe51`, was preserved and
reviewed after the inventory below. See the
[idle follow-up](2026-10-28-idle-followup-and-mechanical-hold.md). This brings
the preserved session-folder count to 26; the earlier 25-folder inventory below
is a dated snapshot. The new log includes brief low-speed movement and parked
idle, not a completed post-drive/fan validation. Running tests are now paused
for the owner-reported driver-side strut center-shaft failure.

# Subsequent survey: 2026-10-29

Three additional parked survey pairs are preserved under
`logs/2026-10-29-channel-survey/`; see [coverage results](2026-10-29-channel-survey.md).
These are three capture sessions inside one survey archive directory, not three
new top-level folders. Their native recordings, CSVs and requested profiles are
retained. Do not count this acquisition survey as three accepted tune validations.

# Later drive intake: 2026-10-29

`paired-20261029-161604-b543b769-v012` is preserved in
`logs/2026-10-29-v012-drive-01/`; see the [drive review](2026-10-29-v012-drive-review.md).
Owner confirms driveway stall while moving off; later parked dips recovered.
The earlier stationary gauge-video capture is separate, preserved under
`logs/2026-10-29-pressure-video-01/`; its video has not been received/reviewed.
Neither capture is a new accepted tune or dynamic fuel-pressure validation.

# Video evidence added: 2026-10-29

The preceding stationary pair now includes preserved phone video, manual gauge
readings and a [pressure/video review](2026-10-29-pressure-video-review.md).
This is added evidence for that existing session, not another engine test or
filmed evidence of the earlier spontaneous stall.

## 2026-11-05 — v035

[Pull review](2026-11-05-v035-pull-review.md): preserved paired-20261105-104453-2eb3afbb-v035; pull 1 6%, pull 2 invalid, pull 3 8%. Peak boost 13.85/15.32 psi for valid pulls; modest leaner shift versus selected v034 pull. No validated knock-retard channel; insufficient evidence for further power changes.

## 2026-11-06 — v037 (IAT & High-Power Logging)

[IAT & Power Review](2026-11-06-v037-iat-thermal-and-power-review.md): preserved `paired-20261106-190723-2cf56851-v037-iat`. 6 WOT pulls across 22.5 min drive; live Intake Air Temp & Cam Angle tracked. Peak boost 18.04–18.67 psi; peak airflow set all-time record at 37.85 lb/min (~410 bhp). IAT rose +12°F to +14°F under 18 psi boost (peaking at 72°–76°F) and recovered in < 55s. ECT held flat at 188°–192°F; 0.0° knock retard; 10.9–11.1 AFR. Production baseline validated.

## 2026-11-25 v042 idle handoff

The 16:50 v042 morechannels capture records an 11.22 s Closed Thr. Decel interval after throttle release, with desired RPM fixed at 944. The separate 16:46 capture records a 303 RPM dip. See the [event comparison](2026-11-25-v042-idle-sweeps.md).
