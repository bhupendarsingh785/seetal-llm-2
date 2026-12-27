# Voice settings — research-based (27 Dec 2026)

| Setting | Value | Kyun (source) |
|---|---|---|
| VAD speech confirm | **200 ms** | Pipecat `start_secs` default 0.2 s [cite:daa92bac] |
| VAD silence (end of turn) | **700 ms** | AWS end-timeout default 640 ms; LiveKit min_delay 0.5 s [cite:7969ee3f] |
| VAD threshold (RMS) | 0.02 | noisy env me badhao [cite:ccf99e62] |
| Barge-in confirm | **200 ms** | barge-in cutoff target ≤150 ms P50 / 250 P95 [cite:82ef4a86] |
| Barge-in threshold | 0.05 | speech ke upar |
| Wake-word gate | on | always-listening privacy liability [cite:fdd9856d] |
| Tick | 60 ms | RMS window |
| TTFA target | ≤550 ms P50 / 950 ms P95 | [cite:82ef4a86] |
| Barge-in on | rakhna | interrupt na ho to "recording" jaisa lagta hai [cite:ccf99e62] |
| Backchannel vs interruption | adaptive chahiye (abhi RMS-only) | "mm-hmm" par mat ruko [cite:9f675ba7] |

Pehle: SPEECH_MS 250, SILENCE_MS 900, BARGE_MS 350 → ab 200 / 700 / 200.
