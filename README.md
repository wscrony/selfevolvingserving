# Self-Evolving Scheduling for Agentic AI

**[Watch the Korean lecture](https://selfserving.streamlit.app/)** · [MP4 with English captions](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v1/MSRA26-ko.mp4) · [63 slides (PDF)](MSRA26.pdf) · [Offline simulator](https://github.com/wscrony/selfevolvingserving/raw/refs/heads/main/MSRA26.html)

The 54-minute, 39-second film follows the 63 reference slides. The 232 visual steps have 487 English captions timed to synthesized Korean narration. The last 15 slides are supplementary material.

Use the slide selector to jump to a chapter. **Slides** opens the step currently on screen. **Simulator** opens the related worked example, and **Limits** shows evidence, possible failure conditions and proposed tests. **Video** takes you back to the film. The PDF shows each slide after the last reveal. The detailed simulations and alternative inputs live in the interactive app.

| Start | Topic |
| --- | --- |
| [00:00](https://selfserving.streamlit.app/) | Why Alice waits for a database |
| [03:37](https://selfserving.streamlit.app/?slide=6) | Five serving layers · [full comparison table](https://selfserving.streamlit.app/?slide=6&view=slides) |
| [07:33](https://selfserving.streamlit.app/?slide=9) | CARTA |
| [10:58](https://selfserving.streamlit.app/?slide=14) | Murakkab |
| [13:27](https://selfserving.streamlit.app/?slide=17) | SymbioSys |
| [17:00](https://selfserving.streamlit.app/?slide=21) | AgentServeSim |
| [21:26](https://selfserving.streamlit.app/?slide=26) | ShadowSched |
| [23:47](https://selfserving.streamlit.app/?slide=29) | RSI-Scale |
| [27:07](https://selfserving.streamlit.app/?slide=33) | Related techniques |
| [35:42](https://selfserving.streamlit.app/?slide=44) | When replay fails and what to test |
| [40:36](https://selfserving.streamlit.app/?slide=49) | Our unpublished Relay experiments |
| [44:30](https://selfserving.streamlit.app/?slide=53) | Eleven background papers |

[English video captions](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v1/MSRA26.en.srt) · [Korean narration transcript](https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v1/MSRA26.ko.srt) · [Bilingual script](cinema/narration.json)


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
python3 cinema/voice.py
python3 cinema/render.py
python3 cinema/test_video.py
```

The first script derives each cue boundary from its synthesized waveform. The second renders the slide at that step, burns English captions into a separate band, adds 63 chapter markers and verifies the audio and video tracks. The test script checks the built player against the local output. The public release contains the MP4 and both caption tracks. Use a new release tag for a new cut and refresh the fallback chapter times.

To rebuild with GitHub Actions, run **Render narrated seminar** first. Within two days, use its run ID in **Publish Korean MP4** with a new release tag such as `msra26-ko-v2`. Verify the new cut before updating the Streamlit release URL.
