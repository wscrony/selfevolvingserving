# Self-Evolving Scheduling for Agentic AI

**[Watch the Korean lecture](https://selfserving.streamlit.app/)** · [MP4 with English captions](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v7/MSRA26-ko.mp4) · [63 slides (PDF)](MSRA26.pdf) · [Offline simulator](https://github.com/wscrony/selfevolvingserving/raw/refs/heads/main/MSRA26.html)

## When does a faster call delay an agent?

[Watch the service study, 12:37](https://selfserving.streamlit.app/?compare=field-slo) · [SLO MP4](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v7/SLO-study-ko.mp4) · [Compare loads](https://selfserving.streamlit.app/?view=study&tab=capacity) · [Hold arrivals fixed](https://selfserving.streamlit.app/?view=study&tab=slo) · [Repeated misses](https://selfserving.streamlit.app/?view=study&tab=accounts) · [GPU deadlines](https://selfserving.streamlit.app/?view=study&tab=gpucheck) · [Protocol and results](field/slo/)

[All 132 blocks](https://selfserving.streamlit.app/?view=study&tab=scope) · [GPU load test](https://selfserving.streamlit.app/?view=study&tab=live) · [New GPU film segment](https://selfserving.streamlit.app/?compare=field-live) · [Offline experiment controls](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v7/SLO-experiments.html)

**Finishing each call sooner can still delay a complete agent turn.** At the recorded arrivals, 841 more calls finish in under 30 s but 59 fewer agent turns finish within 900 s. Across the 65 updated FreeInference blocks, both orders can finish exactly 1,872 of 2,080 turns in time. The best tested throughput at that count falls 9.81%. [Across all blocks](field/slo/populations.md) the answer depends on how the arrival gaps are chosen. The sign changes when we allow mixtures or vary the gaps by about 5%.

On the [one-GPU load sweep](field/slo/live.md), requiring all 32 executions to finish under 30 seconds gives +18.98% for FreeInference, +0.34% for NL2Bash and +4.86% for the airline benchmark. The first-token and token-speed criteria give different outcomes. We report these as our measurements of a scheduling mechanism. The original paper optimizes offline synthesis throughput.

The chapter starts at 2:07:16. [Population checks](https://selfserving.streamlit.app/?compare=field-scope) begin at 2:13:59 and [the new GPU experiment](https://selfserving.streamlit.app/?compare=field-live) starts at 2:15:52. It includes the initial 218-load test, the 1,730-load sensitivity check, and real forward passes with synthetic token IDs and held-out lengths. The public release includes the full lecture, the separate study, subtitle tracks, chapter positions, a standalone interactive file and integrity checksums.

## Experiments on recorded workloads

**[Watch the 16:51 study](https://selfserving.streamlit.app/?compare=field)** · [Experiment MP4](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v5/Trace-study-ko.mp4) · [Inspect the results](https://selfserving.streamlit.app/?view=study&tab=overview) · [Protocols](field/) · [Code and results ZIP](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v5/Trace-study-code-and-results.zip) · [Paired GPU calls](field/gpu/calls.csv)

Our tests use pinned author functions for SymbioSys, independent implementations of key decisions for the other three papers, and a separate one-GPU timing study. These measurements do not reproduce four complete production deployments. The deadline budgets and cumulative rollback test are ours.

| Segment | Lecture | Short film | Results |
|---|---:|---:|---|
| Experimental design | [1:50:25](https://selfserving.streamlit.app/?compare=field) | 00:00 | [Explore](https://selfserving.streamlit.app/?view=study&tab=overview) |
| SymbioSys and held-out grades | [1:51:26](https://selfserving.streamlit.app/?compare=field-symbio) | 01:01 | [Explore](https://selfserving.streamlit.app/?view=study&tab=symbio) |
| AgentServeSim and scheduling pressure | [1:52:26](https://selfserving.streamlit.app/?compare=field-agent) | 02:01 | [Explore](https://selfserving.streamlit.app/?view=study&tab=agent) |
| ShadowSched and infeasible routes | [1:53:51](https://selfserving.streamlit.app/?compare=field-shadow) | 03:26 | [Explore](https://selfserving.streamlit.app/?view=study&tab=shadow) |
| RSI-Scale and later workloads | [1:54:48](https://selfserving.streamlit.app/?compare=field-rsi) | 04:23 | [Explore](https://selfserving.streamlit.app/?view=study&tab=rsi) |
| Initial prompt length and waiting | [1:58:11](https://selfserving.streamlit.app/?compare=field-lengths) | 07:46 | [Explore](https://selfserving.streamlit.app/?view=study&tab=lengths) |
| Five failures under the same test | [1:58:40](https://selfserving.streamlit.app/?compare=field-audit) | 08:15 | [Explore](https://selfserving.streamlit.app/?view=study&tab=transfer) |
| A 6.86× slowdown without an aggregate alarm | [2:01:25](https://selfserving.streamlit.app/?compare=field-rollback) | 10:59 | [Explore](https://selfserving.streamlit.app/?view=study&tab=rollback) |
| RTX 4090 measurements | [2:03:39](https://selfserving.streamlit.app/?compare=field-gpu) | 13:14 | [Explore](https://selfserving.streamlit.app/?view=study&tab=gpu) |
| Research question | [2:06:43](https://selfserving.streamlit.app/?compare=field-close) | 16:18 | [Explore](https://selfserving.streamlit.app/?view=study&tab=overview) |

## Controlled example

**[Play the 12:21 comparison](https://selfserving.streamlit.app/?compare=overview)** · [Interactive inputs](https://selfserving.streamlit.app/?view=compare) · [Short MP4](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v4/Four-methods-ko.mp4) · [Evidence and equations](failure-cases.md)

Two coding agents finish testing at the same instant. Who gets the last slot? Use **Compare** for the case starting in chapter 46. Use **Try inputs** to change A’s output length, B’s deadline and the cost of reloading A. Four tabs explain what each system could observe and control. The timing examples are synthetic.

| Comparison segment | In the lecture | In the short film |
| --- | --- | --- |
| The shared trace | [1:38:03](https://selfserving.streamlit.app/?compare=overview) | 00:00 |
| SymbioSys and a stale plan | [1:40:44](https://selfserving.streamlit.app/?compare=symbio) | 02:41 |
| AgentServeSim and the longer reply | [1:42:00](https://selfserving.streamlit.app/?compare=agent) | 03:56 |
| ShadowSched and the missed deadline | [1:43:26](https://selfserving.streamlit.app/?compare=shadow) | 05:22 |
| RSI-Scale and throughput | [1:44:51](https://selfserving.streamlit.app/?compare=rsi) | 06:47 |
| What remains open | [1:48:34](https://selfserving.streamlit.app/?compare=limit) | 10:31 |

The **2:31:09** lecture includes 63 chapters with 1,145 captions, 25 paper citations and all 253 original simulator scenes and cases. Chapter 46 adds 27 comparison scenes and 33 experiment scenes with Korean narration and English captions. The appendix identifies our unpublished experiments.

## How does a log lead to a new policy?

Open **Policy loops** for nine decisions per method and **25 papers** for the bibliography. **Animated slides** lets you advance one explanation at a time. **Video here** plays the matching explanation in Korean.

[English guide with every decision, source and timestamp](policy-guide.md)

| Method | Citation | Trace and changes | Deployment evidence | Animated slides |
| --- | --- | --- | --- | --- |
| SymbioSys | [24:40](https://selfserving.streamlit.app/?loop=2) | [32:06](https://selfserving.streamlit.app/?loop=2&phase=0) | [Compose a plan](https://selfserving.streamlit.app/?loop=2&phase=6) | [Step through](https://selfserving.streamlit.app/?view=animated&loop=2) |
| AgentServeSim | [36:57](https://selfserving.streamlit.app/?loop=4) | [44:33](https://selfserving.streamlit.app/?loop=4&phase=0) | [Proposed rollout](https://selfserving.streamlit.app/?loop=4&phase=6) | [Step through](https://selfserving.streamlit.app/?view=animated&loop=4) |
| ShadowSched | [50:39](https://selfserving.streamlit.app/?loop=7) | [56:02](https://selfserving.streamlit.app/?loop=7&phase=0) | [Canary vs. offline code](https://selfserving.streamlit.app/?loop=7&phase=6) | [Step through](https://selfserving.streamlit.app/?view=animated&loop=7) |
| RSI-Scale | [1:00:33](https://selfserving.streamlit.app/?loop=8) | [1:07:42](https://selfserving.streamlit.app/?loop=8&phase=0) | [Live switch and rollback](https://selfserving.streamlit.app/?loop=8&phase=6) | [Step through](https://selfserving.streamlit.app/?view=animated&loop=8) |

Use the first selector for chapters and the second for individual calculations or comparisons. **Slides** opens the reference slide. **Simulator** lets you change the inputs. **Limits** shows evidence, possible failure conditions and proposed tests. **Video** returns to the film.

Try [CARTA’s re-fetch calculation](https://selfserving.streamlit.app/?slide=9&step=6), [its reversal at 30%](https://selfserving.streamlit.app/?slide=9&step=16) or [Murakkab’s slower speech recognizer](https://selfserving.streamlit.app/?slide=14&step=16).

| Start | Topic |
| --- | --- |
| [00:00](https://selfserving.streamlit.app/) | Why Alice waits for a database |
| [05:43](https://selfserving.streamlit.app/?slide=6) | Five serving layers · [full comparison table](https://selfserving.streamlit.app/?slide=6&view=slides) |
| [09:55](https://selfserving.streamlit.app/?slide=9) | CARTA |
| [17:35](https://selfserving.streamlit.app/?slide=14) | Murakkab |
| [24:40](https://selfserving.streamlit.app/?slide=17) | SymbioSys |
| [36:57](https://selfserving.streamlit.app/?slide=21) | AgentServeSim |
| [50:39](https://selfserving.streamlit.app/?slide=26) | ShadowSched |
| [1:00:33](https://selfserving.streamlit.app/?slide=29) | RSI-Scale |
| [1:13:16](https://selfserving.streamlit.app/?slide=33) | Related techniques |
| [1:33:47](https://selfserving.streamlit.app/?slide=44) | When replay fails and what to test |
| [2:09:38](https://selfserving.streamlit.app/?slide=49) | Our unpublished Relay experiments |
| [2:14:07](https://selfserving.streamlit.app/?slide=53) | Eleven background papers |

[English video captions](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v5/MSRA26.en.srt) · [Korean narration transcript](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v5/MSRA26.ko.srt) · [Timed bilingual script](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v5/timeline.json) · [Original 54-minute edition](https://github.com/wscrony/selfevolvingserving/releases/tag/msra26-ko-v1)


Alice asks an agent to check a $120 invoice against purchase order 42. The database returns an approved amount of $100. The agent correctly identifies a $20 discrepancy in two runs. Why does only one reply arrive by the 7.1-second deadline?

## Follow one request

1. Start with **Room to spare**. The first model call finishes at 4 seconds. The database lookup takes 2 seconds. While the agent waits, the GPU retains its attention keys and values (KV). The final reply takes another second and arrives at **7.0 seconds**.
2. Choose **Evict before return**. Protection expires at 5.2 seconds. Bob needs memory at 5.5 seconds, so the server reclaims Alice’s cached state. Rebuilding it adds 0.3 seconds. Alice now receives the same answer at **7.3 seconds**.
3. Try **Longer protection**. Alice keeps her state because the example assumes another cache can be reclaimed. Whose work might that delay?

These timings are teaching assumptions. The numerical examples implement selected decisions from the papers. They do not run the full models or reproduce a GPU deployment.

## Find the decision you want to study

Choose **Layer map** to watch the comparison, or open **Simulator** and then **Layer map** to explore it. Read down a system’s column to see what it controls across the workflow, routing, model execution, memory and hardware. Read across a row to compare methods that act on the same part of the service.

| Question | Where to look |
| --- | --- |
| Which model, workflow and device should handle each step? | Murakkab and SymbioSys |
| What can wait, move or be recomputed while a tool runs? | CARTA, AgentServeSim, OasisKV and Tandem |
| When can a simulator guide a live policy change? | ShadowSched and RSI-Scale |
| How do skills, CPU use, attention, model switches and network conditions change the answer? | SKILL-DISCO, Agent workloads, Mosaic, EvoRoute, SHADOWPREFILL and Unified AI Gateway |
| Which claims still need a live test? | [Evidence by slide](evidence.md) · [Limitations and proposed tests](limitations.md) |

The opening example and eight methods have adjustable inputs. Follow each decision from the request through the intermediate calculations to the output. The appendix covers unpublished Relay experiments and eleven background papers.

## Detailed simulator and its separate captions

The English captions advance with the animations. Press **Space** to play or pause, **← / →** to step through a calculation, **↑ / ↓** to change topics and **N** to open the transcript. Use **X** for inputs, **L** for limitations and **V** for the supporting slides.

[Transcript](transcript.md) · [Lecture captions](lecture.en.srt) · [Appendix captions](appendix.en.srt)

The downloadable captions use the default inputs. Changing a scenario can change the explanations and their timing. To use the offline lecture, download the single HTML file and open it in a browser.

## Run locally

The repository includes the built interactive presentation. Streamlit retrieves the movie from this repository’s public release and caches it for playback. From the project directory, run the following commands to serve it with Streamlit.

```sh
python3 -m pip install -r requirements.txt
python3 -m streamlit run streamlit_app.py
```

After editing the slide content or walkthroughs, run `python3 build.py` to rebuild the offline HTML. Run `python3 handout.py` to refresh the evidence and limitations guides from `data.json`.

## Video production

The narration uses the stock F1 Korean voice in Supertonic. The reference slides and captions are in English. No presenter voice was cloned.

Use Python 3.11 with Supertonic, SoundFile, NumPy, Playwright with Chromium, Pillow, Liberation Sans and FFmpeg. Run the following commands from the repository root.

```sh
python3 cinema/cut.py
python3 cinema/dub.py 0 1
python3 cinema/record.py 0 1
python3 cinema/record.py --join
python3 cinema/check_policy.py
python3 cinema/render.py
python3 cinema/verify_walk.py
python3 cinema/test_video.py
```

The cut combines the slide script with the four walk-through scripts in `cinema/walk_*.json`. Each preset runs the original calculation from the interactive lesson. The renderer adds captions to their own band and records chapter markers. Timing comes from each individual speech waveform.

For a local rebuild, generate the original speech with dub.py and the new narration with record.py. The renderer joins both in chapter order. The phase tables in policy-guide.md are generated by running python3 cinema/guide.py against the published timeline. The older releases remain available on GitHub.



### Comparison film

The v4 assembly workflow uses the previous published lecture as the source and inserts the new material at the end of chapter 46. The 81 new bilingual cues are in [race.json](cinema/race.json). Generate their narration with race_voice.py and their animation with race_film.py. The splice.py checks include both sides of the edit. The [comparison verifier](cinema/check_deadlines.py) exhaustively tests both one-slot schedules.


