# Four ways to change a serving policy

[One shared failure case](failure-cases.md) · [Play the comparison](https://selfserving.streamlit.app/?compare=overview) · [Try both orders](https://selfserving.streamlit.app/?view=compare)

Choose **Film** for Korean narration and English captions. Choose **Animation** to step through a decision without sound. In the animation, **Video here** resumes the narrated version at the same point.

The nine steps are a comparison framework for this seminar. When a paper stops before deployment, the example identifies where reported evidence ends. An example prompt illustrates inputs to the generator. It should be read as a reconstruction unless marked as a paper excerpt.

| Decision | SymbioSys | AgentServeSim | ShadowSched | RSI-Scale |
| --- | --- | --- | --- | --- |
| Citation | [24:40](https://selfserving.streamlit.app/?loop=2) | [36:57](https://selfserving.streamlit.app/?loop=4) | [50:39](https://selfserving.streamlit.app/?loop=7) | [1:00:33](https://selfserving.streamlit.app/?loop=8) |
| Log | [32:06](https://selfserving.streamlit.app/?loop=2&phase=0) | [44:33](https://selfserving.streamlit.app/?loop=4&phase=0) | [56:02](https://selfserving.streamlit.app/?loop=7&phase=0) | [1:07:42](https://selfserving.streamlit.app/?loop=8&phase=0) |
| Diagnose | [32:39](https://selfserving.streamlit.app/?loop=2&phase=1) | [45:19](https://selfserving.streamlit.app/?loop=4&phase=1) | [56:19](https://selfserving.streamlit.app/?loop=7&phase=1) | [1:08:01](https://selfserving.streamlit.app/?loop=8&phase=1) |
| Propose | [32:54](https://selfserving.streamlit.app/?loop=2&phase=2) | [45:38](https://selfserving.streamlit.app/?loop=4&phase=2) | [56:43](https://selfserving.streamlit.app/?loop=7&phase=2) | [1:08:20](https://selfserving.streamlit.app/?loop=8&phase=2) |
| Edit | [33:09](https://selfserving.streamlit.app/?loop=2&phase=3) | [46:27](https://selfserving.streamlit.app/?loop=4&phase=3) | [57:19](https://selfserving.streamlit.app/?loop=7&phase=3) | [1:08:40](https://selfserving.streamlit.app/?loop=8&phase=3) |
| Replay | [33:25](https://selfserving.streamlit.app/?loop=2&phase=4) | [47:14](https://selfserving.streamlit.app/?loop=4&phase=4) | [58:09](https://selfserving.streamlit.app/?loop=7&phase=4) | [1:09:16](https://selfserving.streamlit.app/?loop=8&phase=4) |
| Validate | [34:00](https://selfserving.streamlit.app/?loop=2&phase=5) | [48:15](https://selfserving.streamlit.app/?loop=4&phase=5) | [58:47](https://selfserving.streamlit.app/?loop=7&phase=5) | [1:10:17](https://selfserving.streamlit.app/?loop=8&phase=5) |
| Deploy | [35:15](https://selfserving.streamlit.app/?loop=2&phase=6) | [49:02](https://selfserving.streamlit.app/?loop=4&phase=6) | [59:37](https://selfserving.streamlit.app/?loop=7&phase=6) | [1:10:37](https://selfserving.streamlit.app/?loop=8&phase=6) |
| Observe | [36:11](https://selfserving.streamlit.app/?loop=2&phase=7) | [49:49](https://selfserving.streamlit.app/?loop=4&phase=7) | [59:56](https://selfserving.streamlit.app/?loop=7&phase=7) | [1:11:51](https://selfserving.streamlit.app/?loop=8&phase=7) |
| Repeat | [36:36](https://selfserving.streamlit.app/?loop=2&phase=8) | [50:14](https://selfserving.streamlit.app/?loop=4&phase=8) | [1:00:14](https://selfserving.streamlit.app/?loop=7&phase=8) | [1:12:33](https://selfserving.streamlit.app/?loop=8&phase=8) |

## SymbioSys

**Du et al. · arXiv 2612.32668v2 (2026)** · [SymbioSys: Co-Adapting Agentic Workflows and LLM Serving Capacity](https://arxiv.org/abs/2612.32668v2)

The composer uses offline lessons to produce a plan per task. Held-out GPU tests measure the result. The paper does not report continuous online retraining.

### 1. Log

[Film](https://selfserving.streamlit.app/?loop=2&phase=0) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=0)

**Which museum opened first?**

Worked example · invented data · SymbioSys §3.1, §3.3, Fig. 7 · offline learning

| Step | State or decision |
| --- | --- |
| Training set | 20 practice questions, one point per correct answer |
| Question 07 | Which museum opened first, X or Y? |
| Reference | Y opened in 1960. X opened in 1965. |
| Held out | The reporter’s lab question stays out of training. |

Before the reporter asks about the labs, the system practices on other questions. In our invented set of 20 questions, museum Y opened five years before X on question 7.

**A single call leaves no evidence to compare**

Worked example · invented data · SymbioSys §3.3, Fig. 7, Appendix C.2 · Stage I

| Step | State or decision |
| --- | --- |
| Initial template | W0 = Answer only. No rules yet. |
| Execution | 07 &#124; Answer &#124; large model, idle &#124; 6 s &#124; 8 cost units |
| Output | “X opened in 1965, so X came first.” |
| Scorer | Predicted X ≠ reference Y. Score 0. |
| Batch | 12 correct out of 20. Keep all 20 traces. |

The initial workflow asks the large model once. It picks X using only the date for X. The scorer marks it wrong. The teacher sees the reference, step outputs, time and cost.

### 2. Diagnose

[Film](https://selfserving.streamlit.app/?loop=2&phase=1) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=1)

**Which errors share the same missing step?**

Worked example · invented data · SymbioSys §3.3 · teacher inputs and failure analysis

| Step | State or decision |
| --- | --- |
| Group by task | 10 comparisons and 10 single-fact questions |
| Comparisons | 4 right, 6 wrong. Five errors cite only one date. |
| Single facts | 8 right, 2 wrong. Each asks for just one date. |
| Hypothesis | The comparison needs a separate lookup for each date. |

Six of ten comparisons fail. Five of those answers mention just one date. Other questions need a single date. We can test an extra lookup only for comparisons.

### 3. Propose

[Film](https://selfserving.streamlit.app/?loop=2&phase=2) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=2)

**What does the teacher ask the composer to change?**

Worked example · pseudocode · SymbioSys §3.3, Appendix C.4 · illustrative prompt

| Step | State or decision |
| --- | --- |
| Teacher input | W0 + traces + references + edit history + operators |
| Instruction | Suggest one reusable change. Explain when it applies. |
| Rejected rule | if question == 07 then return Y |
| Revised rule | if comparing dates then retrieve evidence for both |
| Recipient | The composer builds a plan for each question. |

The teacher proposes one edit. A rule that memorizes the answer to question 7 goes back for revision. A rule to fetch both dates for a comparison can work on a new question.

### 4. Edit

[Film](https://selfserving.streamlit.app/?loop=2&phase=3) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=3)

**A second edit splits one search into two queries**

Worked example · pseudocode · SymbioSys §3.3, Appendix E, Table A3 · operator examples

| Step | State or decision |
| --- | --- |
| W0 | Answer(question) |
| W1 | Search(question, rounds=2) → Answer(evidence) |
| W1 trace · 07 | Both searches return X. Y is still missing. |
| W2 | Decompose(X, Y) → Search(2 rounds) → Answer |
| New queries | “X opening year” and “Y opening year” |

The first edit allows two searches, but both return records about X. The next edit splits the question. It keeps two searches and directs the second one to Y.

### 5. Replay

[Film](https://selfserving.streamlit.app/?loop=2&phase=4) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=4)

**Run the edited plan on question 7**

Worked example · invented data · SymbioSys §3.3, Eq. 3 · per-task execution and scoring

| Step | State or decision |
| --- | --- |
| Decompose | Input X and Y → two lookup queries |
| Search · round 1 | X archive → opening year 1965 |
| Search · round 2 | Y archive → opening year 1960 |
| Answer | 1960 &lt; 1965 → Y opened first. Score 1. |
| First run | W2 answers 16 of 20 correctly. W1 gets 17. |

The two archives give 1965 and 1960. The earlier date belongs to Y, so the answer earns one point. Across all 20 tasks, the second edit still trails the first by one correct answer.

**Which branch gets the next edit?**

Paper procedure · example scores · SymbioSys §3.3, Eqs. 4–5, Appendix C.2

| Step | State or decision |
| --- | --- |
| Parent pool | Keep the four highest-scoring candidates eligible. |
| Draw a parent | 30% uniform draw, 70% biased toward high scores |
| Example branch | W3 adds Review after W2. It scores 15/20. |
| Record the edit | W2 history now includes the review and its score. |
| Search budget | 20 rounds. Three finalists advance to repeat runs. |

Among the top four, 30% of draws are uniform. The rest favor higher scores. A review step hurts in this example. Its parent records the result. After 20 rounds, three advance.

### 6. Validate

[Film](https://selfserving.streamlit.app/?loop=2&phase=5) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=5)

**Repeated runs change the winning template**

Worked example · invented data · SymbioSys §3.3, Eq. 5, Appendix C.2 · top three shown

| Step | State or decision |
| --- | --- |
| Same 20 tasks | First run + two repeats = 60 answers per candidate |
| W1 · search | 17 + 16 + 15 = 48/60 correct (80%) |
| W2 · split first | 16 + 18 + 17 = 51/60 correct (85%) |
| W3 · add review | 15 + 16 + 17 = 48/60 correct (80%) |
| Keep W2 | Template + rule to split date comparisons |

Each finalist runs twice more. The initial leader, W1, gets 48 correct across 60 attempts. W2 gets 51 right. The system keeps its template and the condition for splitting a question.

**How much accuracy can a faster plan give up?**

Worked example · invented data · SymbioSys §3.4, Eqs. 6–7, Appendix C.3 · Stage II

| Step | State or decision |
| --- | --- |
| Create congestion | Send background requests. Target 4× slower large model. |
| Rerun W2 | No changes. Under this load W2 gets 17/20, or 85%. |
| Paper tolerance | Allow 5 percentage points below this baseline. |
| Quality floor | 85% − 5 points = 80%, or 16 correct out of 20. |
| Example preference | Among eligible plans, prefer lower mean time. |

The paper sends real background requests. We rerun W2 under that load to set the baseline. Here the baseline is 17 out of 20. The paper allows a five-point drop, so 16 correct qualifies.

**What if we move only one step to a smaller model?**

Worked example · invented data · SymbioSys §3.4, Fig. 8, Eq. 7 · new teaching numbers

| Step | State or decision |
| --- | --- |
| Same 20 tasks | Run fresh plans under the same congestion scenario. |
| All large | 17/20 correct &#124; 30 s mean &#124; eligible |
| Medium for Search | 14/20 correct &#124; 12 s mean &#124; reject, misses evidence |
| Medium for Answer | 16/20 correct &#124; 18 s mean &#124; fastest eligible plan |
| Decision | Keep Search on large. Move only Answer to medium. |

Each edit triggers new runs. Moving Search to medium is fastest, but only 14 answers are right. Moving only Answer gives 16 correct in 18 seconds on average. It wins among the eligible plans.

**Four pieces of experience travel to serving**

Worked example · pseudocode · SymbioSys §§3.2–3.5, Fig. 6 · illustrative entries

| Step | State or decision |
| --- | --- |
| Template | Decompose → Search → Answer |
| Task rule | For date comparisons, retrieve both dates. |
| Model capability | Medium can compare dates once both are supplied. |
| Adaptation rule | If large is busy, keep Search there but move Answer. |
| Scope | Combine lessons across scenarios before serving. |

Stage I gives a template and a task rule. Stage II adds what medium can do given both dates. Across congestion scenarios, the system also learns when to move just the answer step.

### 7. Deploy

[Film](https://selfserving.streamlit.app/?loop=2&phase=6) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=6)

**Now the reporter sends a new question**

Worked example · invented data · SymbioSys §3.5, Appendix F, Table A4, Appendix G

| Step | State or decision |
| --- | --- |
| New task | Which lab opened first, A or B? Give both years. |
| Composer input | Task + preference for speed + four learned entries |
| Gateway · last 60 s | Large has 8 queued. Medium has 0 queued. |
| Time per token | Large 4.0×, medium 0.6× the idle large-model time |
| Available now | No reference answer or future scores for this task. |

The lab question is new. The composer gets the task, user preference and four learned entries. The gateway summarizes the past minute. Eight requests wait for large and none for medium.

**One composer call produces an executable plan**

Illustration · JSON excerpt · SymbioSys §3.5, Appendix G, Fig. A1 · fields abridged

| Step | State or decision |
| --- | --- |
| First two steps | Decompose on large → Search on large, two rounds |
| Last step | {"operator":"Answer","after":["Search"], |
| Sample count |  "parameters":{"samples":1}, |
| Assignment |  "model":"M"} |
| Python executor | Wait for Search. Send its evidence to medium (M). |

One composer call assigns decomposition and two search rounds to the large model. The final step depends on Search. The executor gives its results to medium for one answer.

**Follow the evidence to the reporter’s screen**

Worked example · invented data · SymbioSys §3.5, Appendix G · illustrative request timeline

| Step | State or decision |
| --- | --- |
| 0–1 s · compose | Build the plan once. |
| 1–3 s · decompose | Produce separate queries for labs A and B. |
| 3–12 s · search | A archive → 1978. B archive → 1983. |
| 12–15 s · answer | Compare 1978 and 1983. Difference = 5 years. |
| Returned at 15 s | Lab A opened in 1978, five years before B in 1983. |

After planning and decomposition, the two searches find 1978 for A and 1983 for B. Medium answers that A opened five years earlier. This example takes 15 seconds including planning.

### 8. Observe

[Film](https://selfserving.streamlit.app/?loop=2&phase=7) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=7)

**What did the researchers actually run?**

Paper result · GPU benchmark · SymbioSys §4.1, Fig. 9, Tables A6 and A9 · medium load

| Step | State or decision |
| --- | --- |
| Test workload | 600 requests across six benchmarks at medium load |
| Mean quality | 66.1% across benchmark scoring functions |
| Completion time | Mean 34 s, median 14 s, 95th percentile 128 s |
| Included overhead | The composer takes 2.3 s per request on average. |
| Scope | The GPU test measures execution on held-out tasks. |

The paper tests 600 requests across six benchmarks at medium load, separate from our lab example. Mean completion time is 34 seconds. This includes 2.3 seconds on average for composition. The 95th percentile reaches 128 seconds. The mean hides long waits for some requests.

### 9. Repeat

[Film](https://selfserving.streamlit.app/?loop=2&phase=8) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=2&phase=8)

**What changes when a new request arrives?**

Illustration · proposed stress test · SymbioSys §§3.1, 3.5, Appendix F · test is proposed

| Step | State or decision |
| --- | --- |
| Next snapshot | Large now has 0 queued. Medium has 12 queued. |
| Possible next plan | Send both Search and Answer to large this time. |
| Fixed offline rules | The composer uses fresh load data without retraining. |
| Proposed test | Add a queue just after the snapshot. Rerun both plans. |
| Measure | Count correct answers within a 20 s deadline. |

If medium fills up, the next plan can return Answer to large. The learned rules stay fixed. We propose adding a queue just after planning and counting correct replies within 20 seconds.


## AgentServeSim

**Rajib et al. · arXiv 2606.09613v3 (2026)** · [AgentServeSim: Serving-System Simulation and Policy Search for LLM Agent Programs](https://arxiv.org/abs/2606.09613v3)

The searched priority rule was evaluated in simulation. The hardware comparisons cover the starting policies. The rollout and rejection tests in this walkthrough are proposals.

### 1. Log

[Film](https://selfserving.streamlit.app/?loop=4&phase=0) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=0)

**Which repair should get the next model call?**

Worked example · invented trace · Rajib et al. · arXiv:2606.09613v3 · §§3.2–3.3, 4

| Step | State or decision |
| --- | --- |
| Job B · arrives 0 s | Patch a typo, run a slow build, then report the result. |
| Job A · arrives 1 s | Fix a parser, run a quick test, then report the result. |
| Saved per call | Prompt, number of generated tokens and tool duration |
| Our setup | One server, one call at a time. Both jobs need two calls. |
| Question | Can a new queue order lower the average time to a report? |

Return to the scheduling example. B fixes a typo. A repairs a parser. Each job calls the model twice, first to write a patch and then to report test results. With room for one call at a time, which order reduces the average wait for a report?

**Rebuild the event queue from call completions**

Worked example · assumed times · §3.2, Eq. 2 · Tool times stay fixed during replay

| Step | State or decision |
| --- | --- |
| 0 s · B starts | B writes its patch in 1 s. A arrives at 1 s. |
| 1 s · B finishes | Queue the build return at 1 + 5 = 6 s. Start A. |
| 5 s · A finishes | Queue the test return at 5 + 1 = 6 s. |
| 6 s · both return | Place both final calls in the same ready queue. |
| If A finished later | A finish at 5.4 s would move its return to 6.4 s. |

B finishes writing at one second. Its five-second build runs while A uses the model. A finishes at five seconds. Its one-second test puts both jobs back in the queue at six. The simulator rebuilds return times. If A finishes later, its next call moves later too.

### 2. Diagnose

[Film](https://selfserving.streamlit.app/?loop=4&phase=1) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=1)

**Why does the original rule put B first?**

Worked example · assumed state · §§3.2–3.4, Eqs. 3–4 · Appendix F, Listing 3

| Step | State or decision |
| --- | --- |
| Program state | A record tracks prior service, tokens and cache status. |
| A at 6 s | 4 s of service, 20,000 tokens, cached prefix protected |
| B at 6 s | 1 s of service, 2,000 tokens, old prefix evicted |
| Original rule · PLAS | Rank jobs by model service so far. Lower scores go first. |
| Queue order | B wins, 1,000 vs. 4,000 ms. Cache reuse has no vote. |

Each job record tracks model service, context length and cached computation. Assume A can reuse its long prefix while B has lost its cached prefix. The original rule picks B because it used less model time. Time in tools does not count.

### 3. Propose

[Film](https://selfserving.streamlit.app/?loop=4&phase=2) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=2)

**What do the researchers choose before search?**

Paper procedure · §5.3 and Appendix F · Search settings

| Step | State or decision |
| --- | --- |
| Objective | Minimize mean job completion time, from arrival to finish. |
| Target workload | 30 SWE-bench coding jobs at 0.1 arrivals per second |
| Serving setup | Llama 3.1 70B split across two RTX PRO 6000 GPUs |
| Scheduling search | Start with PLAS. Edit the Python priority function. |
| Separate search | For cache retention, start with 2 s of protection. |

The researchers choose 30 coding jobs and minimize mean time from arrival to the final reply. The model spans two GPUs. This search changes the Python code that ranks ready calls. Cache protection is a separate search that starts from a two-second rule.

**What does the code-writing model receive?**

Illustrative prompt · paraphrase · §5.3 and Appendix F · Prompt wording is illustrative

| Step | State or decision |
| --- | --- |
| Examples | Show the three best policies and two diverse alternatives. |
| Task | Edit priority(job). Reduce average completion time. |
| Allowed inputs | Current program state, clock and cache utilization |
| Hidden inputs | Future tool times and output lengths stay in the replay. |
| Expected output | A code change the evaluator can run on the same jobs. |

OpenEvolve shows the model three top policies and two diverse alternatives. This prompt is our reconstruction. Change how the code ranks calls using only current state. The evaluator keeps future events hidden. The model proposes reusable code for ranking jobs.

### 4. Edit

[Film](https://selfserving.streamlit.app/?loop=4&phase=3) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=3)

**How does a candidate change across generations?**

Paper procedure · Appendix F · Search settings and Listings 3–4

| Step | State or decision |
| --- | --- |
| Starting population | OpenEvolve manages 40 policies in two groups. |
| Code edits | Qwen3.7-plus or Claude Sonnet 5 proposes a code diff. |
| First generation | Length and cache terms enter the scheduling rule. |
| After each replay | The time score guides which code to modify next. |
| Final iteration · 50 | A square root reduces the penalty for long prior service. |

OpenEvolve manages 40 policies in two groups. A language model proposes edits to the code. The first generation adds length and cache terms. Replay scores guide subsequent edits. The final edit takes a square root, softening the penalty for jobs with more past service.

**Read the winning edit as a scoring function**

Paper rule · pseudocode · §5.3, Eq. 8 · Appendix F, Listings 3–4 use a protection flag

| Step | State or decision |
| --- | --- |
| Inputs | s = service in seconds, n = context length in tokens |
| Before | return round(1000 &#42; s) |
| New base | base = 1000 &#42; sqrt(s) + 0.03 &#42; n |
| Cache credit | credit = 0.10 &#42; n if job.kv_protected else 0 |
| After | return round(base - credit)    # lowest score goes first |

The new rule adds a length charge to the square root of past service, scaled by a thousand. Following the appendix code, subtract a length-based credit only when protection is active. A lower score wins the queue. This score does not predict the duration of the next call.

### 5. Replay

[Film](https://selfserving.streamlit.app/?loop=4&phase=4) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=4)

**The same two job records now put A first**

Worked example · calculated scores · §5.3, Eq. 8 · Appendix F, Listing 4

| Step | State or decision |
| --- | --- |
| A · base | 1,000 × √4 + 0.03 × 20,000 = 2,600 |
| A · protected | 2,600 − 0.10 × 20,000 = 600 |
| B · unprotected | 1,000 × √1 + 0.03 × 2,000 = 1,060 |
| New queue | A runs before B because 600 &lt; 1,060. |
| If protection ends | A scores 2,600. B moves back to the front. |

At six seconds, A starts at 2,600 and receives a 2,000-point credit. Its score falls to 600. B scores 1,060. The lower score wins, so A now runs first. Without protection, A would score 2,600 and B would lead again.

**How does the simulator time a model call?**

Paper procedure · Fig. 1 and §4 · LLMServingSim 2.0 and ASTRA-Sim

| Step | State or decision |
| --- | --- |
| Build a batch | Take ready calls by priority and check cached prefixes. |
| Compute | Use measured operator times for this model and device. |
| Communication | Model transfers across GPUs with measured bandwidth. |
| Timing adjustment | Use a measured correction for the shape of the batch. |
| Output | Advance the clock and post the next completion event. |

The simulator batches calls by priority and checks which prefix computations it can skip. It uses measured operator timings and the bandwidth between GPUs. A correction accounts for batch shape. The simulated clock advances to the next event.

**Run both rules through the last reply**

Worked example · assumed times · Our one-call replay · No hardware measurements

| Step | State or decision |
| --- | --- |
| Assume final costs | A reuses its prefix and takes 0.3 s. B needs 1.0 s. |
| PLAS · B then A | B runs 6.0–7.0 s. A runs 7.0–7.3 s. |
| Candidate · A then B | A runs 6.0–6.3 s. B runs 6.3–7.3 s. |
| Effect on A | A gets its report 1.0 s earlier. |
| Effect on B | B gets its report 0.3 s later. |

For this example, assume the last calls take 0.3 seconds for A and one second for B. Under the original rule, B finishes at seven seconds and A at 7.3 seconds. Reversing the order saves A one second but makes B wait an extra 0.3 seconds.

### 6. Validate

[Film](https://selfserving.streamlit.app/?loop=4&phase=5) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=5)

**Score the edit using both developers’ waits**

Worked example · calculated score · §5.3 · Fitness formula applied to our two jobs

| Step | State or decision |
| --- | --- |
| Job completion time | Subtract arrival from finish. A arrived at 1 s, B at 0 s. |
| PLAS mean | [(7.3 − 1) + (7.0 − 0)] / 2 = 6.65 s |
| Candidate mean | [(6.3 − 1) + (7.3 − 0)] / 2 = 6.30 s |
| Fitness | 6.65 / 6.30 = 1.056. Above 1 beats the seed. |
| Decision | Rank the candidate higher for this replay. |

Subtract each arrival from its finish time. Remember that A arrived one second into the run. Mean wait falls from 6.65 to 6.30 seconds. Dividing the old mean by the new one gives 1.056. The candidate wins this replay. A real server still needs a separate check.

**What did the authors actually validate?**

Paper measurements and simulation · Fig. 2, §§4–5.1 · Table 2, §5.3 · Appendix F

| Step | State or decision |
| --- | --- |
| Hardware check | 20 simulator and vLLM comparisons used fixed TTL and PLAS. |
| Mean timing error | Within 5.5% on B200 and 5.2% on RTX PRO 6000 |
| Scheduling search | Simulated mean fell from 2,619.4 to 2,545.8 s, down 2.8%. |
| Lower arrival rate | At 0.02 jobs per second, simulated mean fell by 2.3%. |
| Evidence limit | The hardware comparison tested the starting rules. |

The authors compared real and simulated serving in 20 settings using the original rules. The reported 2.8 percent improvement for the new scheduler comes from simulation. At a lower arrival rate, the simulated gain was 2.3 percent. Live gains remain unverified.

### 7. Deploy

[Film](https://selfserving.streamlit.app/?loop=4&phase=6) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=6)

**Where would the new code run in vLLM?**

Paper interface · worked example · §4 and §5.3 · Adapter path illustrated with A and B

| Step | State or decision |
| --- | --- |
| Implementation | Load the same Python policy through the vLLM adapter. |
| At a call release | Pass current job state to the priority function. |
| Example return | priority(A) = 600 and priority(B) = 1,060 |
| Serving queue | The scheduler can admit A first when only one slot opens. |
| Evidence limit | A compatible adapter does not establish a live rollout. |

The paper describes an adapter that lets vLLM run the same Python policy. At release, the policy reads current state. In our example, A scores 600 and gets the free slot. This shows where the code can run. The study does not establish a production rollout.

**How could an operator test the switch safely?**

Proposed rollout · no live run · Our deployment checklist · Beyond the paper

| Step | State or decision |
| --- | --- |
| Stage two servers | Load the original rule on one and the candidate on another. |
| Replay unseen jobs | Match arrivals, model, devices and memory limits. |
| Gate | Require lower mean and no worse 99th-percentile wait. |
| If both pass | Try the candidate on a small pool of whole jobs. |
| Fallback | Keep the old policy ready for the next arrivals. |

Here is our proposed rollout. Run the two policies on separate, matched test servers. Use unseen jobs. Require a lower mean and no increase in the 99th percentile of waiting time. Only then try a small pool of jobs. Route new arrivals back to the original server if needed.

### 8. Observe

[Film](https://selfserving.streamlit.app/?loop=4&phase=7) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=7)

**A longer report can reverse the decision**

Proposed test · assumed times · Our counterexample · Replay arithmetic only

| Step | State or decision |
| --- | --- |
| New test case | Same visible state. A now generates a longer report. |
| Final call costs | A takes 2 s instead of 0.3 s. B still takes 1 s. |
| PLAS · B then A | B ends at 7, A at 9. Mean = (7 + 8) / 2 = 7.5 s. |
| Candidate · A then B | A ends at 8, B at 9. Mean = (7 + 9) / 2 = 8.0 s. |
| Decision | Reject this switch on mean alone. Keep PLAS. |

Suppose A needs two seconds to write a longer report. The scheduler cannot see that in advance. B first gives a mean of 7.5 seconds. A first delays B enough to raise the mean to eight. The mean fails our gate, so keep PLAS. Two jobs are too few to evaluate rare delays.

### 9. Repeat

[Film](https://selfserving.streamlit.app/?loop=4&phase=8) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=4&phase=8)

**Feed the failure back into the next search**

Proposed follow-up · illustrative · Our next iteration · Search mechanism from §5.3, Appendix F

| Step | State or decision |
| --- | --- |
| Diagnosis | A cached input can still produce a long output. |
| Record for analysis | Save order, service, protection and final wait per job. |
| Next edit to test | credit = min(0.10 &#42; n, 1000) if protected else 0 |
| Recompute | A scores 1,600 vs. B at 1,060. B leads in both cases. |
| Trade-off | The cap also loses the short-report win. Retest on new jobs. |

Reusing input can still leave a long answer to generate. Log queue order, protection and wait. Try capping the credit at 1,000. A scores 1,600, so B goes first in both examples. The cap also loses the benefit for short reports. Evaluate the next edit on fresh jobs.


## ShadowSched

**Wang et al. · arXiv 2612.14428v1 (2026)** · [ShadowSched: Optimizing LLM Scheduling Continually with In-Production Shadow Simulation](https://arxiv.org/abs/2612.14428v1)

Tuned weights reached a live canary. The new code in Algorithm 1 was evaluated in simulation. The two comparisons use different baselines and percentiles.

### 1. Log

[Film](https://selfserving.streamlit.app/?loop=7&phase=0) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=0)

**Where did the contract request spend its time?**

Illustration · invented log · ShadowSched §4, Fig. 8 · gateway trace

| Step | State or decision |
| --- | --- |
| Request R | A lawyer asks for one clause in a 4,000-token contract. |
| Arrival | 1,000 ms · anonymized input · 80 output tokens |
| Gateway log | The first token arrived at 1,088 ms. |
| Target | Time to first token (TTFT) = 1,088 − 1,000 = 88 ms |

A lawyer asks about a clause in the same contract. The request arrives at 1,000 ms. The gateway logs lengths and anonymized input. Can we reduce the 88 ms wait for the first token?

### 2. Diagnose

[Film](https://selfserving.streamlit.app/?loop=7&phase=1) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=1)

**Why does a good cache match lose time?**

Illustration · invented state · Appendix D, Algorithm 1 · example state at 1,000 ms

| Step | State or decision |
| --- | --- |
| A · 75% cached | 1,000 new tokens · 25 ms of prompt processing |
| B · 50% cached | 2,000 new tokens · 50 ms of prompt processing |
| Queue snapshot | A has one request waiting. B has none. |
| Since the snapshot | One more went to A. Its virtual finish is 1,050 ms. |
| Cost to R | A needs 50 + 25 = 75 ms. B can start now: 50 ms. |

Server A has cached three quarters of the contract. It can process the rest faster than B. One more job went to A after the queue snapshot. Its estimated wait is now 50 ms. B would finish prompt processing 25 ms sooner. Other overhead still contributes to the first token.

### 3. Propose

[Film](https://selfserving.streamlit.app/?loop=7&phase=2) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=2)

**Two searches start from the same router**

Paper procedure · §4, Fig. 8 and §6.2 · Cases 1 and 4

| Step | State or decision |
| --- | --- |
| Starting point | Engineers provide routing rules and tunable weights. |
| Path A · tune | Replay one input window per configuration. |
| Path A · keep | Rank by simulated latency. Keep the strongest settings. |
| Path B · rewrite | Give the tuned router to a coding agent for further edits. |

Path A keeps the engineers’ rules and searches weights by replaying the same requests. Path B starts from the tuned router. A coding agent can change the scoring function itself.

**What could the coding agent try next?**

Illustration · example prompt · §4, Appendix D · reconstructed brief

| Step | State or decision |
| --- | --- |
| Given | Tuned code, a replay harness and observed delays |
| Goal | Reduce first-token latency on this trace. |
| Hypothesis | A stale queue count makes a busy server look free. |
| Candidate edit | Charge for time to finish and newly dispatched work. |
| Feedback | Replay, compare with the tuned baseline, revise. |

Here is an illustrative brief. Use the tuned code and replay harness to reduce first-token latency. Turn the stale-queue hypothesis into an edit. Replay the trace and compare it with the tuned version.

### 4. Edit

[Film](https://selfserving.streamlit.app/?loop=7&phase=3) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=3)

**How does the generated rule change the score?**

Paper algorithm · simplified notation · Appendix D, Algorithm 1 · Qwen-Plus short

| Step | State or decision |
| --- | --- |
| Before | s = base score with the tuned weights |
| Added time cost | w = max(free − now, 0)    S = time for uncached input |
| New score | s ← s − 16 × (w + S) / 50 ms |
| Queue correction | s ← s − 4 × queued − 16 × sent since snapshot |
| Selection | Keep the top k servers. Sample with weight 2^s. |

The published rule subtracts 16 points per 50 ms of estimated waiting and prompt processing. Deduct four points per queued request and sixteen per dispatch since the snapshot. Among the top candidates, each extra point doubles the sampling weight.

**Follow R through the new router**

Worked example · two candidates · Algorithm 1 · invented scores and times

| Step | State or decision |
| --- | --- |
| Old scores | A = 80     B = 60     A was favored. |
| Revised A | 80 − 16 × 75 / 50 − 4 × 1 − 16 × 1 = 36 |
| Revised B | 60 − 16 × 50 / 50 − 0 − 0 = 44 |
| Draw from both | B leads by 8 points. P(B) = 256 / 257. |
| If B is drawn | free[B] ← 1,000 + 50 = 1,050 ms. Count this dispatch. |

Starting at 80, A loses 24 points for time and 20 for requests. Its final score is 36. B scores 44. An eight-point lead gives B a 256 in 257 chance when both are eligible. Suppose B wins. The router updates its finish time to 1,050 ms for the next request.

### 5. Replay

[Film](https://selfserving.streamlit.app/?loop=7&phase=4) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=4)

**What replaces a GPU during replay?**

Paper procedure · §§5.1–5.2, Figs. 9–13 · simulated cluster

| Step | State or decision |
| --- | --- |
| Before replay | Profile kernels, network transfers and KV reads or writes. |
| Predict | Map batch shape and sequence lengths to event durations. |
| On the CPU | Run router and engine logic. Connect dependent events. |
| Clock | Advance logical time as events finish. Rebuild queues. |
| Output | A new route changes cache contents and future waits. |

Profile GPU kernels, network transfers and cache I/O once, then predict each event’s duration. CPU simulation recomputes routing and event order. An earlier placement changes the next wait.

**Why can two correct timings give a wrong total?**

Worked example · invented times · §5.1, Fig. 9 · dependency and overlap example

| Step | State or decision |
| --- | --- |
| Cache transfer | Start at 0. Finish at 12 ms. |
| Independent compute | Start at 0. Finish at 20 ms. |
| Join | Both inputs are ready at max(12, 20) = 20 ms. |
| Dependent work | Start at 20. Add 5 ms. Finish at 25 ms. |
| Serial model | 12 + 20 + 5 = 37 ms. It overcounts by 12 ms. |

Suppose a 12 ms cache transfer and 20 ms of independent computation start together. The next 5 ms must wait for both. Completion is 25 ms. A serial model would predict 37.

### 6. Validate

[Film](https://selfserving.streamlit.app/?loop=7&phase=5) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=5)

**Which comparison tests the simulator?**

Paper procedure · §4, Fig. 8 · online shadow validation

| Step | State or decision |
| --- | --- |
| Path A | 212 settings → one finalist on Qwen-Plus short |
| Live service | Only the deployed router answers the real user. |
| Two CPU copies | Feed both routers the same live arrivals for 12 hours. |
| Accuracy check | Compare the current simulation with production. |
| Policy check | Compare the candidate and current simulations. |

Back on path A, one of 212 settings advances. Both simulated routers receive 12 hours of live arrivals. Production still answers users. Compare the simulated incumbent with reality to test fidelity. Compare the two simulations to predict a winner. The candidate has no live measurement yet.

**When does the system recommend a change?**

Paper procedure and result · §4 · §6.2 Case 1, Fig. 17

| Step | State or decision |
| --- | --- |
| Window | Six continuous hours → 72 five-minute TTFT averages |
| Error | Average the absolute percentage errors. Limit: 8%. |
| If the check fails | Find the faulty module, recalibrate and restart search. |
| If both checks pass | Recommend the faster candidate to engineers. |
| Forecast · Case 1 | Mean TTFT down 11% · 90th percentile down 25% |

Over six hours, average the absolute percentage errors of 72 five-minute means. The limit is 8%. A failed check restarts calibration and search. A reliable predicted win goes to engineers. The predicted reductions were 11% for the mean and 25% for the 90th percentile.

### 7. Deploy

[Film](https://selfserving.streamlit.app/?loop=7&phase=6) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=6)

**Path A reaches users. Where does path B stop?**

Paper result · deployment boundary · §6.2 Cases 1 and 4 · Figs. 17 and 20

| Step | State or decision |
| --- | --- |
| Path A · approved | Four comparable, independent production clusters |
| Control group | Two clusters keep the original settings for 24 hours. |
| Canary group | Two use the tuned settings on live requests. |
| Path B · held back | The new scoring code needs router changes and ablation. |

Engineers tested the tuned settings for 24 hours on two clusters. Two others kept the original. The new code we calculated needed router changes and further testing. It stayed in simulation.

### 8. Observe

[Film](https://selfserving.streamlit.app/?loop=7&phase=7) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=7)

**Which latency improvements reached users?**

Paper results · different baselines · §6.2 · Case 1 live versus Case 4 simulated

| Step | State or decision |
| --- | --- |
| A · live baseline | Original production router |
| A · tuned weights | Mean TTFT fell 13%. The 90th percentile fell 27%. |
| B · replay baseline | The tuned router over a one-day trace |
| B · rewritten code | Mean TTFT fell 8%. The 95th percentile fell 13%. |
| Read separately | Different baselines, percentiles and evidence. |

With tuned weights, live mean latency fell 13% and the 90th percentile fell 27%. The code’s 8% and 13% gains are simulated against the tuned router. Do not add the gains.

### 9. Repeat

[Film](https://selfserving.streamlit.app/?loop=7&phase=8) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=7&phase=8)

**What restarts the search after release?**

Paper result · separate workload · §4 and §6.3, Fig. 21 · Qwen3.8-Max

| Step | State or decision |
| --- | --- |
| Next baseline | Monitor the newly deployed policy against live logs. |
| Another cluster | On Qwen3.8-Max, 5–17% of cache saves failed. |
| Effect | Missing prefixes require more work. The queue grows. |
| Burst | Even the revised model had 48% error during the burst. |
| Action | Inspect save failures and queue timing before retuning. |

A deployed winner becomes the next baseline. On another model, failed saves forced recomputation. Error reached 48% during a burst even after calibration. Check saves and queues before retuning.


## RSI-Scale

**Lan et al. · arXiv 2612.40527v1 (2026)** · [RSI-Scale: Evolving Agentic Data Synthesis Systems at Scale in Minutes](https://arxiv.org/abs/2612.40527v1)

The authors switched running policies on a synthesis cluster and measured recovery. The numbers for the two waiting jobs in our example are illustrative.

### 1. Log

[Film](https://selfserving.streamlit.app/?loop=8&phase=0) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=0)

**Which coding agent gets the last slot?**

Worked example · invented trace · RSI-Scale §4.1 and Fig. 7 · signals available at decision time

| Step | State or decision |
| --- | --- |
| Session 1 | Replica R2 holds its prompt while a test runs. |
| New jobs, in order | L has 8,000 input tokens. S has 1,000. |
| Admission limit | 3 of 4 active slots taken. Admit one job. |
| KV cache on R2 | 18,000 of 20,000 token positions used (90%). |
| Still unknown | When the test ends and how long each reply will be. |

A coding agent is running tests. Server R2 still holds the computed state of its prompt. Only one job fits the active pool. The longer prompt arrived first, but the cache is 90% full.

### 2. Diagnose

[Film](https://selfserving.streamlit.app/?loop=8&phase=1) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=1)

**Why does arrival order matter?**

Worked example · cache arithmetic · RSI-Scale §§4.1–4.2 · simplified cache with no shared prefix

| Step | State or decision |
| --- | --- |
| Assumption | Both new prompts go to R2 and need fresh space. |
| Free cache | 20,000 minus 18,000 leaves 2,000 positions. |
| Admit L first | 8,000 needed. Evict 6,000 idle positions. |
| Test finishes | Session 1 must recompute any evicted prompt blocks. |
| Admit S first | 1,000 needed. All cached blocks survive this step. |

Assume both prompts need fresh space. The longer one would evict 6,000 idle token positions. A returning agent must recompute any lost blocks. The short prompt fits without eviction.

### 3. Propose

[Film](https://selfserving.streamlit.app/?loop=8&phase=2) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=2)

**What does the code generator actually see?**

Illustrative prompt · paraphrased · RSI-Scale §§4.1–4.2 and 5.2 · inputs to a rewrite

| Step | State or decision |
| --- | --- |
| Operator’s contract | Keep every call, its lengths and its dependencies. |
| Workload profile | Coding agents return in bursts. R2 cache use = 90%. |
| Seed and diagnosis | First arrival wins. Evictions rise on long prompts. |
| Task for the model | Revise admission. Keep routing and server roles fixed. |
| Output | Executable policy code, tested away from live traffic. |

The operator sets the rules. The model gets those rules, a workload profile, code and diagnostics. Here the model edits only admission order. Its code runs separately from the live service.

### 4. Edit

[Film](https://selfserving.streamlit.app/?loop=8&phase=3) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=3)

**The first edit always prefers the shorter prompt**

Illustrative pseudocode · RSI-Scale Fig. 11 · starting rule adapted, V1 invented

| Step | State or decision |
| --- | --- |
| Shared limit | room = max(0, cap - active)   # 4 - 3 = 1 |
| Before · V0 | return waiting[:room] |
| V0 result | [L, S] gives L the slot. |
| After · V1 | return sort_by_length(waiting)[:room] |
| V1 result | [S, L] gives S the slot, even with ample memory. |

The original code takes the front of the queue. The long job L arrived first. V1 sorts by length. S wins even with free memory, so new short jobs can keep delaying L.

**The second edit uses cache pressure**

Example cutoffs · pseudocode · RSI-Scale Fig. 11(1) · the paper uses symbolic thresholds

| Step | State or decision |
| --- | --- |
| V2 input | p = used_cache / total_cache |
| High pressure | if p &gt; 0.80: order = shortest_first(waiting) |
| Low pressure | elif p &lt; 0.40: order = longest_first(waiting) |
| Middle range | else: order = waiting |
| Result | return order[:room]   # 90% picks S, 30% picks L |

V2 puts short jobs first above 80% cache use and long jobs first below 40%. At 90%, S wins. At 30%, L wins. The two thresholds are examples we chose for this walkthrough.

### 5. Replay

[Film](https://selfserving.streamlit.app/?loop=8&phase=4) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=4)

**Replay the work, recompute the timing**

Worked example · invented times · RSI-Scale §5.1 and Fig. 9 · Sim-Scale event replay

| Step | State or decision |
| --- | --- |
| Recorded sequence | Model call, then a 3 s test, then a follow-up call. |
| Run with V0 | First call ends at 8 s. Follow-up is ready at 11 s. |
| Run with V2 | First call ends at 6 s. Follow-up is ready at 9 s. |
| Simulator | Rebuild queues and cache state for each policy. |
| Inputs kept fixed | Prompt and output lengths, tool delay and call order. |

Replay the same work under each policy. An 8-second first call plus a 3-second test gives 11 seconds. If that call finishes at 6 seconds, the next is ready at 9. The simulator rebuilds queues and caches.

**Which runs earn a score?**

Worked example · invented counts · RSI-Scale §§4.1 and 5.2 · eligibility before scoring

| Step | State or decision |
| --- | --- |
| Scale up the test | Many copies of the task, 2 replicas, orders A and B. |
| Execution test | Timeout, skipped call or early follow-up? Reject. |
| Load test | At least 2 runnable calls must wait at all times. |
| Failed trial | Queue dips to 1 in order B. No score for that trial. |
| V1 and V2 | Assume both pass all checks on both orders. |

Replay many tasks in two orders on two servers. Skipping a call or starting one too early fails. At least two runnable calls must wait throughout each scoring window. Assume V1 and V2 both pass.

**One bad order changes the score**

Worked example · invented rates · RSI-Scale §5.2, Eq. 1 · output tokens per second after warmup

| Step | State or decision |
| --- | --- |
| Reference A, B | 1,000 and 1,000 output tokens per second. |
| V1 · short first | 1,320 and 980 give ratios 1.32 and 0.98. |
| V1 score | The lower ratio is below 1. Score = 0.98. |
| V2 · pressure rule | 1,040 and 1,090 give ratios 1.04 and 1.09. |
| V2 score | Both reach 1. Score = sqrt(1.04 x 1.09) ≈ 1.065. |

V1 gains 32% in one order but loses 2% in the other. Its score is the lower ratio, 0.98. V2 beats the reference in both orders. Its score is their geometric mean, about 1.065.

### 6. Validate

[Film](https://selfserving.streamlit.app/?loop=8&phase=5) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=5)

**Freeze the code before testing on unseen orders**

Worked example · invented scores · RSI-Scale §5.2 · promotion at the end of cold-start search

| Step | State or decision |
| --- | --- |
| Freeze V2 | No edits during the longer test on fresh orders C, D. |
| Minimum ratio | Assume 1.04 and 1.09 again. Both reach 1. |
| Best initial policy | Score on C and D = 1.030. |
| Decision | 1.065 exceeds 1.030. Send V2 to runtime checks. |
| If the scores tie | Keep the best initial policy. |

Freeze V2. Run longer tests on unseen orders C and D. Assume the same two ratios hold. Both ratios must reach one. V2 must also beat the best initial policy. A tie keeps that policy.

### 7. Deploy

[Film](https://selfserving.streamlit.app/?loop=8&phase=6) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=6)

**Rebuild the candidate’s memory from real events**

Illustrative handover · pseudocode · RSI-Scale §4.3, Figs. 7–8 · verify and replay placements

| Step | State or decision |
| --- | --- |
| Verify V2 | Reject forbidden imports. Launch V2 in isolation. |
| Placement log | Session 1 ran on R2. Its next call is in progress. |
| Replay | V2.route(observation, actual_placement = R2) |
| Ignore suggestion | Even if V2 suggests R1, the actual placement was R2. |
| Rebuilt state | V2 now knows where session 1 really ran. |

Check the code and start V2 in isolation. The two policies may store their state differently. Replay real placements into V2. Even if it suggests R1, session 1 actually ran on R2.

**When can every router switch?**

Worked example · two routers · RSI-Scale §4.3 and Fig. 7 · shadow execution and commit

| Step | State or decision |
| --- | --- |
| Shadow run | Both policies see live requests. Only V0 acts. |
| Router A ready | Router B is still catching up. Keep V0 everywhere. |
| Router B ready | Both confirm the same pending version, V2. |
| Commit | All routers activate V2 between policy calls. |
| First new decision | V2 sees 90% pressure and admits S before L. |

Both policies see live traffic. V0 stays in control while either router is still preparing. When both routers are ready for V2, they switch together between calls. V2 can now admit S first.

**What happens to the session already on R2?**

Paper procedure · session example · RSI-Scale §4.3 and Fig. 7 · continuity across the switch

| Step | State or decision |
| --- | --- |
| Before the switch | Session 1 is generating output on R2. |
| At the switch | R2 finishes that call without interruption. |
| First later turn | Keep session 1 on R2 to reuse its cached prefix. |
| Subsequent turns | V2 can choose a replica again. |
| If a role changes | Finish active calls before changing the server role. |

The call already running on R2 finishes there. Its first turn after the switch also goes to R2. That first turn can reuse its cached prompt. Later turns can follow the new routing policy.

**What if V2 fails after the switch?**

Illustrative failure branch · RSI-Scale §4.3 · runtime fallback and admission pause

| Step | State or decision |
| --- | --- |
| Standby | Keep V0 ready during a grace period. |
| Failure | V2 takes too long to return a decision. |
| Rollback | Restore V0 for the next decision. |
| If V0 is unavailable | Pause new admissions. Keep active sessions in place. |
| Other triggers | Crashes, invalid actions or a throughput drop. |

Keep V0 ready for a grace period. If V2 misses its decision deadline, restore V0. If fallback is unavailable, pause new admissions and keep active sessions on their current servers.

### 8. Observe

[Film](https://selfserving.streamlit.app/?loop=8&phase=7) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=7)

**How fast was recovery in the fault test?**

Paper measurement · 8 nodes · RSI-Scale §4.3, Fig. 8 · separate live fault-injection run

| Step | State or decision |
| --- | --- |
| Three live updates | 3.2, 4.0 and 4.3 ms from start to finish. |
| Before activation | Invalid policies rejected in 0.1 to 0.7 ms. |
| Division by zero | Fault detection and rollback took 155.7 ms. |
| 35.1% rate drop | Rollback commit alone took 0.7 ms. |
| Client impact | 0 request errors and 0 truncated replies in this run. |

In the paper’s eight-node test, detecting a divide-by-zero fault and rolling back took 155.7 ms. After a throughput drop, 0.7 ms measured only the rollback commit. No replies were cut short.

**What changed in the 64-node experiment?**

Paper measurement · 64 nodes · RSI-Scale §6.6 and Appendix A, Table 5 · Cluster-Max

| Step | State or decision |
| --- | --- |
| Workload | Coding and proof tasks, 24 attempts, tight KV memory. |
| Comparison | Same gateway, 15 minutes, frozen vs live updates. |
| Frozen policy | 12,437 output tokens per second. |
| Live updates | 18,170 output tokens per second, up 46.1%. |
| Measurement limit | These rates do not count correct answers by deadline. |

A separate 64-node test compared frozen and updated policies on the same gateway over 15 minutes. Live updates raised output tokens per second by 46.1%. Timely correct answers require another count.

### 9. Repeat

[Film](https://selfserving.streamlit.app/?loop=8&phase=8) · [Animation](https://selfserving.streamlit.app/?view=animated&loop=8&phase=8)

**What triggers the next policy change?**

Paper procedure and timing · RSI-Scale §§4.3, 6.5–6.6 and Table 5 · separate time scales

| Step | State or decision |
| --- | --- |
| New workload | A full 12-round initial search took 18 to 25 minutes. |
| Short burst | Every 4 to 5 s, adjust admission and concurrency caps. |
| Persistent change | Read fresh telemetry alongside the active policy. |
| Background model | Propose a targeted edit or keep the current code. |
| 64-node example | From telemetry to deployment, median time was 38.9 s. |

The initial 12-round search took 18 to 25 minutes. A faster loop adjusts limits every 4 to 5 seconds. For lasting changes, use fresh data to edit or retain the active code. This skips another full search.

**Could the long job still wait too long?**

Proposed test · invented scenario · Our proposed check beyond RSI-Scale §5.2 · no measured result

| Step | State or decision |
| --- | --- |
| New trace | Cache use stays at 90%. One short job arrives per slot. |
| After 20 openings | V2 gives all 20 slots to short jobs. L still waits. |
| Blind spot | A busy queue can hide one job waiting indefinitely. |
| Next candidate | Prioritize L after it misses 5 openings. |
| Retest | Compare worst wait, throughput and timely correct answers. |

Back in our example, short jobs take all 20 openings. The queue stays busy while L keeps waiting. Try a limit of five skips, then compare worst wait, throughput and timely correct answers.

## Sources in lecture order

| Film | Citation | Paper |
| --- | --- | --- |
| [09:55](https://selfserving.streamlit.app/?cite=3) | Shi et al. · arXiv 2612.14381v1 (2026) | [CARTA: Coordinating Session Admission, Context Compaction, and Cache Eviction for Memory-Constrained LLM Agent Serving](https://arxiv.org/abs/2612.14381v1) |
| [17:35](https://selfserving.streamlit.app/?cite=1) | Chaudhry et al. · OSDI 2026 | [Murakkab: Resource-Efficient Agentic Workflow Orchestration in Cloud Platforms](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) |
| [24:40](https://selfserving.streamlit.app/?cite=2) | Du et al. · arXiv 2612.32668v2 (2026) | [SymbioSys: Co-Adapting Agentic Workflows and LLM Serving Capacity](https://arxiv.org/abs/2612.32668v2) |
| [36:57](https://selfserving.streamlit.app/?cite=4) | Rajib et al. · arXiv 2606.09613v3 (2026) | [AgentServeSim: Serving-System Simulation and Policy Search for LLM Agent Programs](https://arxiv.org/abs/2606.09613v3) |
| [50:39](https://selfserving.streamlit.app/?cite=7) | Wang et al. · arXiv 2612.14428v1 (2026) | [ShadowSched: Optimizing LLM Scheduling Continually with In-Production Shadow Simulation](https://arxiv.org/abs/2612.14428v1) |
| [1:00:33](https://selfserving.streamlit.app/?cite=8) | Lan et al. · arXiv 2612.40527v1 (2026) | [RSI-Scale: Evolving Agentic Data Synthesis Systems at Scale in Minutes](https://arxiv.org/abs/2612.40527v1) |
| [1:13:16](https://selfserving.streamlit.app/?cite=9) | Guo et al. · Findings of EMNLP 2026 | [SKILL-DISCO: Distilling and Compiling Agent Traces into Reusable Procedural Skills](https://aclanthology.org/2026.findings-emnlp.2260.pdf) |
| [1:15:54](https://selfserving.streamlit.app/?cite=10) | Choi et al. · arXiv 2609.19947 (2026) | [Not All AI Agents Are Equal: Characterizing Resource and Performance Dynamics](https://arxiv.org/abs/2609.19947) |
| [1:17:40](https://selfserving.streamlit.app/?cite=11) | Yao et al. · arXiv 2605.07719v3 (2026) | [Mosaic: Efficient CPU–GPU Coordinated Block-Sparse Attention for Long-Context Decoding](https://arxiv.org/abs/2605.07719v3) |
| [1:19:24](https://selfserving.streamlit.app/?cite=5) | Xiao et al. · arXiv 2608.08097v2 (2026) | [OasisKV: Scaling In-Decode KV Cache Beyond HBM with Lookahead Sparse Prefetching](https://arxiv.org/abs/2608.08097v2) |
| [1:23:35](https://selfserving.streamlit.app/?cite=12) | Zhang et al. · arXiv 2601.02695 (2026) | [EvoRoute: Experience-Driven Self-Routing LLM Agent Systems](https://arxiv.org/abs/2601.02695) |
| [1:25:55](https://selfserving.streamlit.app/?cite=13) | Qiu et al. · arXiv 2611.13176 (2026) | [SHADOWPREFILL: Keeping Your Next Model Warm for Per-Step Model Routing in Agentic LLM Serving](https://arxiv.org/abs/2611.13176) |
| [1:27:39](https://selfserving.streamlit.app/?cite=6) | Namboori et al. · arXiv 2612.14344 (2026) | [Tandem: Keeping Every Agent Program Fast with Program-Aware KV Reuse](https://arxiv.org/abs/2612.14344) |
| [1:31:37](https://selfserving.streamlit.app/?cite=14) | Lu et al. · arXiv 2609.06940 (2026) | [Unified AI Gateway: A Framework for Joint Model Routing and KV Cache Management](https://arxiv.org/abs/2609.06940) |
| [1:57:16](https://selfserving.streamlit.app/?cite=17) | Xiao et al. · arXiv 2612.15033 (2026) | [NetGenie: Revisit Rule-based Bandwidth Estimation for Real-time Communications via Large Language Models](https://arxiv.org/abs/2612.15033) |
| [1:58:57](https://selfserving.streamlit.app/?cite=18) | Zhang et al. · arXiv 2603.05904v1 (2026) | [LUMINA: LLM-Guided GPU Architecture Exploration via Bottleneck Analysis](https://arxiv.org/html/2603.05904v1) |
| [2:00:20](https://selfserving.streamlit.app/?cite=19) | Long et al. · APNet 2026 | [OptiFlow: Towards LLM-Driven Optimization of Collective Communication Algorithms](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/) |
| [2:02:05](https://selfserving.streamlit.app/?cite=20) | Hwang et al. · MLSys 2023 | [Tutel: Adaptive Mixture-of-Experts at Scale](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf) |
| [2:03:20](https://selfserving.streamlit.app/?cite=21) | Xiong et al. · USENIX ATC 2024 | [SuperBench: Improving Cloud AI Infrastructure Reliability with Proactive Validation](https://www.usenix.org/system/files/atc24-xiong.pdf) |
| [2:05:10](https://selfserving.streamlit.app/?cite=22) | Li et al. · SIGCOMM 2016 | [ClickNP: Highly Flexible and High-performance Network Processing with Reconfigurable Hardware](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/) |
| [2:06:36](https://selfserving.streamlit.app/?cite=23) | Li et al. · SOSP 2017 | [KV-Direct: High-Performance In-Memory Key-Value Store with Programmable NIC](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/) |
| [2:08:09](https://selfserving.streamlit.app/?cite=24) | Niu et al. · USENIX ATC 2020 | [NetKernel: Making Network Stack Part of the Virtualized Infrastructure](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11) |
| [2:09:27](https://selfserving.streamlit.app/?cite=25) | Wu et al. · NSDI 2026 | [Offloading Cloud Network Services at Production Scale with SONiC DASH SmartSwitch](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng) |
| [2:10:53](https://selfserving.streamlit.app/?cite=26) | Chen et al. · SOSP 2021 | [Forerunner: Constraint-based Speculative Transaction Execution for Ethereum](https://doi.org/10.1145/3477132.3483564) |
| [2:12:33](https://selfserving.streamlit.app/?cite=27) | Wang et al. · ICML 2025 | [EpiCoder: Encompassing Diversity and Complexity in Code Generation](https://arxiv.org/html/2501.04694v3) |
