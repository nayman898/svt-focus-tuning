# v039 wideband comparison and reported fuel faults

The paired capture shows both a time shift and a persistent difference between
the VCM Innovate LC-2 channel and SCG-1 serial AFR. After aligning the traces,
VCM reads a median **0.29 AFR higher** across 576 pairs. The middle 90% of the
differences is **+0.14 to +0.41 AFR**. Median differences across four roughly
10-second segments are +0.28 to +0.30 AFR. A difference in timing alone does
not account for the offset.

| Measurement | VCM | SCG |
| --- | ---: | ---: |
| Exported observations | 4,758 rows | 606 valid AFR rows |
| Median AFR in overlap, before point matching | 15.24 | 14.99 |
| Observed AFR span in the full streams | 13.92–16.96 | 13.85–16.33 |
| Median row spacing | 10 ms | 34 ms, with gaps |

The VCM export includes 211 adjacent duplicate timestamps with different
channel values. Export spacing and changing interpolated values do not establish
independent analog sample rate. SCG valid rows average 12.2 per second across
the capture.

The best match in this idle capture is **SCG elapsed = VCM Offset + 1.15 s**
(correlation 0.973). Nearby segment fits recover 1.15–1.16 s. The UTC metadata
estimate is +0.18 s, so the fitted adjustment includes roughly 0.97 s beyond
timestamp origin. That difference can combine recording timestamp conventions,
buffering and signal response. It is not an independently measured analog or
serial transport delay and should not be carried into other sessions.

Compare the programmed SCG-1 yellow-wire endpoints with the actual VCM
conversion function, then check ground reference if the endpoints match.
The SCG logger uses serial lambda multiplied by 14.7. Innovate documents the
programmable analog output default as 7.35 AFR at 0 V and 22.39 AFR at 5 V.
The VCM CSV labels channel 40053 as Innovate LC-2 and leaves the unit blank.
The numeric traces support an AFR interpretation here, with the conversion
still unverified. Prefer serial lambda as the reference for this comparison.
A 0.29 AFR offset is about 0.10 V **if** the default transfer applies. The
measured bias does not establish a ground fault or a universal correction.
[Innovate SCG-1 manual](https://www.innovatemotorsports.com/wp/content/uploads/2022/05/SCG-1-Manual.pdf)

The owner reports recurring fuel pressure sensor and pump voltage CELs.
The exact codes and freeze frames were not in the log files. The paired
idle trace shows **44.87–45.30 psi** from the PCM pressure channel, **174–180 F**
ECT, and **866–1,023 RPM**. The separate PROLINK-only capture reached
39.48 psi at zero RPM. Its pressure reading is not timed to a DTC.
The pump duty PID is a command. The relay conversion bypasses the factory
FPDM, so duty cannot establish actual pump terminal voltage. No raw rail
sensor voltage or PCM supply voltage was captured in the pair.

Read the exact current, pending, and stored codes and freeze frames before
clearing anything. A rail sensor circuit code directs the check toward raw
FRP voltage, reference/return, wiring and a simultaneous independent gauge.
A pump monitor code needs to be interpreted against the relay wiring, with
pump terminal voltage and ground drop measured if relevant. Steady idle
pressure in this short window cannot rule out an intermittent circuit fault,
a prime/shutdown event, or a pressure error under load.

The earlier standalone recording and the paired v039-labelled capture are
independent. The first attempted paired session had no usable SCG samples.
The second session has a partial readiness manifest and usable SCG and VCM
data. VCM STFT, Air Load and absolute TPS are entirely blank. Neither this
AFR comparison nor the idle RPM range validates the warm-restart catch trial.
No calibration change follows from this capture.
