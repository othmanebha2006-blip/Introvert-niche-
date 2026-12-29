# Sound design of the 3 reference videos

Measured from waveform, spectrogram, alignment and pitch tracking. Nobody listened, so timbre words are
inferred from spectra; items marked (?) are guesses. v1 = Mexico, v2 = Monaco (comic), v3 = Albania.
v1's file is 6.0 dB quieter than the other two (same audio, lower export); v1 levels below are given +6 dB.

## 0. The five rules that make the sound
1. **Almost no SFX.** Voice + one music bed carry it. Only 1-3 story sounds per episode, always when the script *names* the sound (knock, holes in the door, rod in ground, handle).
2. **Hook = slowing prize-wheel clicks -> air riser -> 0.18 s of true silence -> huge hit on the white flash.** Identical sample for sample in all 3 (correlation 0.998); only the voice changes.
3. **The bed is cut dead just before the twist line.** The twist is said on a dry, empty track. Then the hit / drone returns.
4. **Dark bed only climbs.** No beat, no melody: sub note + sliding strings, about +5-6 dB from the first half to the end.
5. **Comic = switch between happy music and the SAME horror bed on hard picture cuts.** The music switch is the joke.
No whooshes on cuts, no pop on titles, no pop on captions, no heartbeat, no knife sound were found. Do not add them everywhere.

## 1. Voice
| | value |
|---|---|
| Type | one adult male, low, same voice in all 3; steady enough to be TTS (?) |
| Median f0 | about 100-105 Hz (10-90 %: 82-138 Hz). Stressed openings 120-140, sentence ends fall 2-4 semitones to 83-95 |
| Pace | body 2.7-2.85 words/s including pauses (160-170 wpm); 3.6-4.0 words/s while talking |
| Sentence | 5-6 words average |
| Pauses | after . , ? median 0.44-0.54 s (middle half 0.32-0.66). New age / new scene 0.6-0.8 s. Before "And the worst part?" **1.5-1.6 s**. Inside a sentence nearly 0 |
| Tone | flat, calm, close, storyteller; no shouting, no smile even in v2. "You owe nothing" (v2 51.8) has no voiced pitch and no energy under 200 Hz: it is most likely **whispered** |
| EQ | high-passed near 80 Hz; body 100-250; main energy 400-630; presence 2.5-4 k; sibilants up to 16 k |
| Compression | steady: speech RMS -18 to -19.5 dBFS in every section, peaks stopped at -2 dBFS |
| Reverb | practically dry: falls 20 dB in 0.1 s, then a faint tail below -55 dBFS. Mono, centre |

Hook line is 0.0-1.75 s. Place name starts 4.72, place detail 5.95-6.2, story starts 7.36.

## 2. Music
### Hook (all 3)
0-4.2 s: sub hum 52 Hz (G#1) with faint 104 / 156 / 209, breathing about every 1.35 s, -20 to -27 dBFS RMS.

### Dark bed (v1, v3)
- **Atonal, no tempo.** One sub note at a time, 38-70 Hz, moving every few seconds by 1-4 semitones (heard: 52, 46, 57, 56, 50, 45, 65, 50, 66, 70 Hz).
- On top: bowed-string-like cluster, about 115-650 Hz with harmonics to 5 k, wide stereo. Each group slides 1-3 semitones up or down over 3-6 s, notes 1-2 semitones apart (e.g. 220 + 317 + 338 Hz).
- Level in the voice gaps: **-25 dBFS first half, -20 second half, about -16 just before the cut** = 6 dB under the voice early, 1-3 dB under at the peak. Air noise rises in the last 2 s.
- The same music is reused; from about 30 s in v1 the edit sits 5.58 s later in v3, so the peak lands on the twist in both. **Align the END of the bed to the twist, not the start.**

| moment | v1 | v3 |
|---|---|---|
| hit + ringing cluster (-12 dBFS RMS) | 4.39 | 4.39 |
| bed drops about 10 dB as the story starts (cut frame 216) | 7.2 | 7.2 |
| climb starts | ~32 | ~40 |
| bed stops dead | 58.7 | 64.27 |
| dry line | "Good money." 59.15 | "My son doesn't." 64.45 |
| return | 59.95 ringing cluster, NO hit (soft) | **65.29 full hit** |
| last facts | bed fades to -31 | fades to -27 |
| "Search ..." | nearly dry | nearly dry |

### Comic bed (v2)
- About **117.5 BPM**, 4/4, centre Eb major / C minor. One chord per bar (2.04 s), roughly Abmaj7 - Fm7 - Bb - Ebmaj7. Kick on every beat (pitch drops into about 60 Hz), light hats/shaker between beats, sustained keys (?), round bass. Sounds like happy lounge / travel-ad music.
- Louder than the dark bed: **-18.5 dBFS in gaps, about equal to voice RMS**, which stays clear because of its presence band.
- Do not copy the progression. `comic_bed()` uses its own chords and melody at 112 BPM.

| v2 time | sound | picture |
|---|---|---|
| 4.40 | happy music, no boom | Monaco, confetti |
| 22.0 | hard cut to horror bed | "That night" |
| 28.55 | hard cut to happy | "It's the butler" |
| 32.4 | horror | dad disappears |
| 37.0 | happy | "He has a tan" |
| 41.4 | horror | someone knocks |
| 51.75-53.0 | **silence under** "You owe nothing" | tax letter 0 EUR |
| 53.03 | happy + chime | |
| 54.5 | horror | "And the worst part?" (night) |
| 56.0 | happy | "There is no worst part." |
| 69.4 | happy music ducks out in 0.2 s | |
| 69.53 | **full dark hit** + ringing cluster | "Don't get used to it." |

## 3. SFX list
### Hook, frames 0-216
| time / frame | sound | description | level | length |
|---|---|---|---|---|
| 0.04-3.33 / 1-100 | globe wheel clicks | click under 15 ms, broadband to 16 k, rings at 1.28 k and 2.4 k. Gaps: 33 ms at start, 46 ms at 0.9 s, 77 at 1.7, 104 at 2.1, 148 at 2.5, 238 at 2.9, last 408 ms. About 48 clicks. Constant friction: rate falls in a straight line | clicks about -24 dBFS envelope above 1 k | 3.3 s |
| 0-4.2 / 0-126 | sub hum | see above | -20 to -27 RMS | 4.2 s |
| 2.85-4.20 / 86-126 | riser | soft noise whose top opens 1 k -> 12 k, plus tones sliding up about 4-5 semitones from 200 / 270 / 390 Hz | noise -35, tones -30 | 1.35 s |
| **4.22-4.39 / 127-131** | **silence** | digital zero. The knife "falls" here | none | 0.17 s |
| **4.39 / 132** | **hit** on white flash | sub 33-41 Hz, thunk 60-120 Hz that dies in 0.3 s, noise to 10 k dying in 0.4 s, dark cluster ringing on | peak -2, RMS -8 to -10 | hit 0.4 s, ring 2.8 s |
| 4.4-7.2 | title and place name | **no own sound**: title rides on the hit, place name appears on the word | | |
| 7.2 / 216 | cut to story | bed simply drops | -12 -> -25 | |
The knife has no separate stab or "shing": the stab IS the 4.39 hit.

### Story
| video, time | event | description | peak in mix |
|---|---|---|---|
| v1 31.64, 32.09 | rod into the ground | 2 thumps falling 230 -> 160 Hz in 0.1 s + short dull noise | about -8 |
| v2 23.0-24.0 | footsteps (?) | very faint thumps under 100 Hz, nearly masked by voice; stop at "They stop" | very low |
| v2 27.35-27.95 | handle turns | squeaky tone 600 -> 800 Hz, about 9-10 wobbles/s, harmonics to 10 k | -28 per partial |
| v2 41.48, 41.73, 41.98 | 3 knocks on door | falling 170 -> 115 Hz + click, 0.25 s apart | about -5 |
| v2 53.03 and 62.82 | "0 EUR" / "0 %" chime | 2093 Hz, then 75 ms later 2637 + 3951 Hz, fades 0.4 s | -26 to -29 per partial |
| v3 39.18, 39.43, 39.68 | 3 shots / holes in door | falling 140 -> 75 Hz + longer noise burst (0.1 s) to 16 k | about -5 |
| v3 54.54, 54.82, 55.10 | 3 knocks | 170 -> 90 Hz + 20 ms click, 0.28 s apart. **Voice is silent under them** | -4 to -8 |
After about 73 s (v3 79 s) you hear TikTok's own end card, not the video. Do not imitate it.

## 4. Mix recipe
Voice first, then everything else at gain 1.0 from sfx.py (already levelled for this voice).

1. **Voice**: high-pass 80 Hz; cut 2 dB at 250-300; +2 dB at 3-4 k; de-ess 6-8 k; compress 3:1, 5 ms / 80 ms, 4-6 dB of reduction; set speech RMS to **-19 dBFS**, peaks to -2. Mono, no reverb.
2. **Dark bed**: -25 dBFS RMS first half, automated to -20, then -16 in the last 2 s. `drone_bed(build=True)` does this.
3. **Comic bed**: -19.5 dBFS RMS. If the words are not clear on a phone go down 2-3 dB before anything else.
4. **Hit**: peak -2.5. Clicks: peak -14.5. Hum: -20.5 RMS. Riser: peak -14.
5. **Knocks / shots**: peak -5 to -8. Creak and chime: peak -20. Footsteps, paper, cloth: -15 to -23. Sea, rain, wind: -36 RMS, optional.
6. **Ducking**: none is obvious in the references (the bed barely moves between word and gap). Use a light 2-3 dB only, 30 ms / 250 ms: `duck()`.
7. **Silence**: 0.18 s before the first hit; bed off for 0.9-1.3 s around the twist line. Never fill them.
8. **Master**: `limit(mix, -1.5)`.

| | integrated | true peak |
|---|---|---|
| v1 | -21.2 LUFS (too quiet) | ~0 dBFS* |
| v2 | -16.1 | ~0* |
| v3 | -15.7 | ~0* |
| **target** | **-15.5 LUFS, +/-0.7** | **-1.5 dBTP or lower** |

*Over the whole file, end card included. Hook line alone is about -18 to -19 LUFS, first hit and title about -14 (v3), story -16.5.

## 5. notes/sfx.py
48 kHz, stereo float32, numpy + scipy, no samples. `python3 sfx.py folder` renders everything (already in `aud/out/`). `drone_bed` is the slow one: about 10 s for 30 s of sound on a busy machine.

**Hook**: `globe_spin tick_times hook_drone riser knife_drop stab_impact title_pop hook(key, comic)`
**Beds**: `drone_bed(dur, key, build, lift_db) comic_bed(dur, bpm, key) room_tone`
**Story**: `knock(kind='door'|'shot'|'ground') chime door_creak heartbeat pulse whoosh paper cloth low_growl footsteps water_ambience(kind='sea'|'rain'|'wind')`
**Mix**: `place(track, sound, t) duck(bed, voice) limit(mix)`

```python
from sfx import *
tr = np.zeros((int(total * SR), 2))
place(tr, hook('A'), 0)                               # flash on frame 132
bed = drone_bed(t_twist - 6.9, 'A')                   # its END is the dead stop before the twist
place(tr, duck(bed, voice[int(6.9*SR):]), 6.9)        # overlaps the end of the hook ring
for k in range(3): place(tr, knock(seed=k), t_knock + .27 * k)
place(tr, stab_impact('A'), t_after_twist_line)
out = limit(tr + voice[:, None], -1.5)                # voice = mono 48k, speech RMS -19 dBFS
```
- **Globe picture**: rotation p = 1-(1-t/3.15)^2 lands with the clicks; call `tick_times()` to react to each one.
- `knife_drop`, `title_pop`, `heartbeat`, `whoosh`, `paper`, `low_growl`, ambiences are **extras**: the references do not use them. Maximum 1-3 story sounds per episode.
- Root is A (55 Hz) instead of the reference's G#, chords, melody and click pitch are ours.

### How close it is
Checked by spectrogram side by side and by band levels.
| | reference | ours |
|---|---|---|
| click times, last five | 2.36 2.51 2.69 2.92 3.33 | 2.33 2.47 2.65 2.94 3.33 |
| dark bed in gaps, early | -23.6 to -25.1 | -25.7 |
| dark bed in gaps, late | -18.9 to -20.1 | -21.4 average of the last 15 s, -17.5 in the last 3 s |
| early dark bed 25-60 / 120-250 / 250-500 / 1-2 k | -24..-27 / -32 / -34..-38 / -49..-53 | -29 / -33 / -35 / -46 |
| comic bed total | -18.6 | -19.5 |
Known gaps: the comic bed is darker than the reference above 1 k (about 5-15 dB), and our hit loses its sub faster than the original, whose sub swells again at about 5.3 s. No sound peaks above -2.5 dBFS, none clip. **A person still needs to listen once on a phone**: comic_bed, low_growl and door_creak are the ones most likely to sound synthetic.
