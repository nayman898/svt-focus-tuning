# v038 cold start, idle dips, and warm-restart rev-to-stall

Follow-up: the owner requested a calibration trial. The saved and verified
[v039 candidate](../tunes/v039-startup-idle-spark-margin.md) tests two startup
spark adder cells. The findings below document the original v038 analysis.

Owner confirms **v038-ps-disable.hpt** was installed for both recordings. The
genuine Greddy BOV replaced the knockoff; it vents to atmosphere **upstream of
the MAF**, not between the MAF and throttle body. No other tune/hardware change
was reported. Functional equivalence of the two valves is unproven. The second
recording was shortly after a **warm restart**, not a continuous extension of
the first. Water/meth remains OFF under the standing owner instruction.

**Decision: v038 has a documented return-to-idle stall and is not validated for
reliable starts/idle recovery.** Treat inherited settings as unvalidated,
including settings untouched by our revisions. Prioritize the warm-start
spark-limit/air-control handoff, retain fueling and actuator explanations, and
investigate the cold-start voltage sag separately. No tune was edited or flashed.

## Capture quality and provenance

| Recording | Preserved original files | Rows / VCM offsets | Coverage and limits |
| --- | --- | --- | --- |
| `2026-11-22-v038-crank-idle` | `log.csv`, `vcm.hpl` | 23,297 / 1.432–557.638 s | All 20 data channels populated; one duplicate timestamp; four gaps above 0.30 s, totaling 15.113 s; ECT 52–174 F |
| `2026-11-22-v038-rev-stall` | `log.csv`, `log.hpl` | 528 / 1.423–13.750 s | STFT entirely blank; other 19 data channels populated; no gaps above 0.30 s or duplicate timestamps; ECT 188 F throughout |

Neither folder contained a paired SCG/wideband recording, original session
manifest, run card, or saved active channel configuration. These missing items
are not reconstructed as if captured. Derived intake cards/analysis are labeled
retrospective. Measured AFR/lambda, IAC valve position, engine runtime, idle-air
adaptation, idle-speed source, VSS and dedicated clutch state are unavailable.

CSV creation labels are 17:37:53 and 17:53:55, while local filesystem times are
around 12:48/12:54. A five-hour timezone explanation is plausible but unverified;
all analysis uses each recording's independent VCM offsets. No cross-file clock
alignment or startup time inferred from wall clocks is used.

Cold-log gaps: 132.636–134.325, 170.618–172.819, 179.688–182.750 and
476.605–484.766 s. Metrics exclude intervals over 0.30 s and duplicate intervals.
Weights are previous-value interval durations; extrema/quantiles use exported
rows, with P5/P95 explicitly row weighted. Exported rows are asynchronous and
often interpolated, not independent ECU samples.

The first log's STFT channel is labeled `%` but stays fixed at approximately **1.00632**
until 484.944 s, then varies around 1.0. Do not interpret this as a trustworthy
percentage, normalize it speculatively, or conclude fueling is centered from
it. The second log has no STFT values. Commanded lambda is also not measured
mixture. Raw pressure-sensor voltage is retained without an assumed psi transfer;
pump commanded duty does not establish delivered pump output in the relay-fed
return system.

## Cold start: a separate electrical/fueling question

![Cold startup](2026-11-22-v038-startup.png)

At ECT **52 F**, module voltage falls to **6.9375 V at 4.454 s**, before the first
reported rotating RPM. It remains below 9 V for approximately **0.610 s**, using
the export's interval weights. This is a logged module-voltage observation,
not a battery-terminal measurement or a proven ECU reset.

First positive RPM is **170.5 at 4.712 s**; RPM first exceeds 400 at **6.751 s**,
500 at **6.821 s**, and 1,000 at **7.127 s**. Thus first reported rotation to
500 RPM takes **2.109 s**; the exact key/starter engagement time is not logged.
Do not label the whole pre-start recording as continuous cranking. Fuel Source
changes from Cranking to Cold Eng. / Startup at **6.772 s**. Initial flare peaks
at **1,936.75 RPM**. No subsequent stall occurs in this recording.

The unusually low module-voltage minimum justifies comparing battery-post and
PCM-supply/ground voltage during a normal next start before changing cranking
fuel to compensate. Battery condition, relocated-battery cable/ground drop and
starter load remain competing explanations; this trace does not identify the
failed component. Inherited cranking fuel ECM44519 also remains an audit target,
but rich commanded values and a narrowband warming from startup cannot prove
flooding or justify a numeric fuel correction.

Closed Loop Active becomes Yes at **74.018 s**, Fuel Source becomes Stoich at
**74.040 s**, and FMEM remains No. These states persist through the idle dips.
The log ends at 174 F, so it does not validate a fully hot idle or fan cycle.

## Idle stumbles: centered mean, persistent excursions

![Repeated idle dips](2026-11-22-v038-idle-dips.png)

The closest preserved comparison is v025, using closed-throttle observations
at **160 <= ECT < 176 F**, after 30 s, absolute TPS below 185 counts. This is a
temperature-matched contextual comparison, not an isolated v038 A/B experiment:
v025 predates intervening calibration changes and the BOV replacement.

| Metric | v025 | v038 |
| --- | ---: | ---: |
| Valid observed duration | 127.911 s | 134.229 s |
| RPM mean | 951.86 | 951.77 |
| RPM minimum–maximum | 860.25–1,026.0 | **836.5–1,015.25** |
| Row-weighted P5–P95 | 907.0–984.09 | **901.11–990.75** |
| RPM SD, row weighted | 23.04 | 27.73 |
| Time-weighted absolute error from logged desired | 19.38 RPM | **23.56 RPM** |
| Valid time outside desired +/-50 RPM | 2.61% | **5.77%** |
| Time below desired by >100 RPM | 0 s | 0.070 s |
| Time below desired by >200 RPM | 0 s | 0 s |
| Qualified >50-RPM undershoot events | 8 | 12 |
| Mean IAC command | 39.07% | 36.19% |

Events enter below desired minus 50, end on recovery to desired minus 25, and
require at least 0.10 s accumulated below the entry threshold; gaps censor an
event. In the matched current window their mean start-to-release duration is
**0.266 s**, maximum **0.345 s**, about **5.36 events per valid minute**. These are
analysis descriptors, not ECU thresholds or all perceptible disturbances.
The full post-30 s warmup has 32 qualified events, with a changing target.

The deepest settled-target dip is **836.5 RPM at 452.505 s**, desired **944**.
IAC is **41.67%**, spark **29.5 degrees / Base–MBT**, voltage **13.75 V**, and FRP
sensor **3.071 V** at that row. The >50-RPM episode spans 452.366–452.711 s,
with 0.320 s below the entry band; the following three seconds reach 992.25 RPM.
The >100-RPM undershoot lasts only about 0.070 s, so it does not qualify for the
separate minimum-duration >100 event count. Report both the minimum and duration.

Lower IAC command than v025 does not itself prove less actual bypass air.
Spark and IAC corrections accompany the dips; a fuel-source/CL/FMEM transition
does not. The data does not uniquely separate fueling, base air, feedback gain,
IAC delivery or a mechanical disturbance. Reducing corrective spark solely to
flatten the timing trace would remove demonstrated recovery behavior.

## Warm restart: the failed catch after the final rev

![Rev-to-stall](2026-11-22-v038-rev-stall.png)

There are multiple throttle applications. The first reaches approximately
2,300 RPM and recovers near idle; later applications are closely spaced and
the final peak is **3,882.75 RPM at 7.413 s**. Treat this as a multi-blip sequence,
not a controlled single 3,500-RPM step.

| VCM offset | Actual / desired RPM | IAC command | Spark | Observation |
| --- | --- | ---: | --- | --- |
| 1.423 s | 949.25 / 944 | 42.42% | 0 degrees, Idle Feedback | Warm engine, CL No, Cold Eng. / Startup fuel source |
| 7.413 s | 3,882.75 / 944 | 45.84% | +1.25, Closed Thr. Decel | Final peak after throttle closes |
| 9.113 s | 1,070 / 944 | 45.65% | -1, Idle Feedback | Idle spark source has returned before target crossing |
| 9.204 s | 939.5 / 944 | 46.88% | -2, Idle Feedback | RPM crosses the target with little torque margin |
| 9.463 s | 604.25 / 944 | 71.11% | +22, Idle Feedback | Recovery effort rises after a severe undershoot |
| 9.559 s | 441.75 / 944 | 89.87% | +29.5, Base / MBT | Failed recovery |
| 9.631 s | 441.75 / 944 | 100% | +29.5, Base / MBT | Actuator command saturates |
| 10.201 s | 0 / 944 | 100% | +29.5, Base / MBT | Recorded stop; owner confirms stall |

Target crossing to first zero RPM takes **0.997 s**. Recorded underspeed is
censored by the engine stop; there is no recovery/overshoot to report.

During much of the fall, IAC stays around **45.8%**, above the initial 42.4%
idling command. Therefore the trace does not show the IAC simply being shut.
It also does not prove delivered bypass air was adequate, or that dashpot
preposition/decay/clip and idle-entry timing are correct. The response to a
100% command is not a valve-position test.

Upstream O2 falls near zero **before** the failed catch. This is compatible
with lean combustion, misfire/exhaust oxygen, or a transient fueling/airflow
problem; it cannot establish AFR. There is no Fuel Source=DFCO event. Fuel is
Cold Eng. / Startup during most of the fall, briefly Stoich at 9.857 s and
Cranking at 10.249 s. Do not explain this event as confirmed DFCO activation.
Voltage and FRP voltage deteriorate during the deep RPM collapse; a primary
pressure/electrical failure before the collapse is not established.

## Inherited calibration audit and competing explanations

The saved v038 versus v037 Editor comparison lists only the power-steering
pressure-switch setting. That verifies file differences, not successful ECU
readback or the correctness of inherited engine calibration.

The strongest new audit target is **startup spark arbitration**. The warm
restart starts near **0 degrees at target RPM**, while the later settled-target
part of the first recording uses approximately **12 degrees near target**.
Archive and current read-only evidence identify **ECM44568** (Spark Maximum
Cold Start vs. ECT vs. ERT) and **ECM44569** (its RPM/load adder). The full current
44568 displayed matrix matches the archived v017 capture; its body unit is
degrees, but axis-unit/help details were not captured. Fresh reads of 44569,
44519 and 44579 did not populate correctly, so those remain archive-supported,
not freshly verified values. The inherited
table has substantially negative early-runtime limits and large positive
adders, making a near-zero resulting limit plausible in the warm-start region.
This is a mechanism hypothesis, not a measured final spark-limit calculation:
actual runtime, requested/limited spark and all arbitration terms are absent.

HP Tuners describes these as a startup maximum-spark limit and its adder,
separately from nominal idle timing. This supports auditing their interaction
before changing the nominal idle spark table or proportional gain.
[Official Ford spark parameter descriptions](https://www.hptuners.eu/help/vcm_editor_parameters_ford_eng_spark_advance.htm).

Also include **ECM44603 low-load maximum spark versus time** and nominal idle
spark **44579/44578** in the limiter audit. Archived low-load timing tapers
toward zero with accumulated low-load time; its live timer/applicability are
unlogged. The confirmed recent restart makes startup arbitration the closer
initial hypothesis, without clearing this additional inherited limiter.

Air handoff remains a co-leading concern. Audit **ECM32984 decay, 32988
preposition, 32986 minimum, 32945 VSS clip, 44247/44248/44249 enable/hysteresis,
44252 neutral clip, 44213/12262/44214 idle eligibility**, P/N base air
**44242** and ECT/runtime compensation **44243**, along with startup and
accessory adders. These settings require strategy-specific units/arbitration;
their inherited status is not acceptance evidence. Missing VSS and idle-speed
source prevent proving which air-control branch was active in this stall.

**Decay and preposition are not untouched:** v028 changed the low-airflow decay
entries and reduced the 2,150-RPM preposition entry; later lineage retained
those changes. Review our changes as well as the previous tuner's settings.
The old claim that displayed zero decay necessarily creates an infinite hang
was stronger than the preserved evidence. Official generic help calls decay a
time delay, so do not treat its number as a verified airflow-per-second
decrement or assume larger numbers always retain more/less air.
[Official Ford idle parameter descriptions](https://www.hptuners.eu/help/vcm_editor_parameters_ford_eng_idle.htm).

BOV response, MAF transient/reversion behavior, injector/transient fueling,
IAC delivery and other physical disturbances remain alternatives. The confirmed
upstream BOV location does not match a valve installed between MAF and throttle;
its real behavior still requires observation. Neither its replacement nor its
brand establishes fault or equivalence.

## Decision and one next card

**Insufficient evidence for a numeric calibration change; documented failure
of warm-restart recovery.** Preserve v038 as the tested source, without calling
it a reliable idle baseline. Current review does not reinstate any older tune
as a proven fix for this symptom. No new candidate or automatic rollback is
selected from these unmatched conditions.

Next use the [warm-restart observation card](../docs/v038-warm-restart-observation.md):
paired capture before a naturally occurring warm restart, no intentional revs,
and observe early versus later idle timing/air/fuel states for up to 270 s if
stable. Add runtime and idle-speed source only if the small channel trial keeps
core data usable. An instability or stall ends the observation. This resolves
the startup-state question before attempting another high-RPM return-to-idle
test. Capture normal-start electrical measurements separately when available;
do not bundle electrical hardware or fuel/air/spark changes into one trial.

Private records beside the two originals contain SHA-256s, all channel coverage,
gap definitions, analysis helper hashes, event windows and retrospective owner
notes. Plots preserve source samples and gaps without smoothing. The comparison
uses only the selected v025 input, not a reprocessing of the entire archive.
