# Agentic AI serving

This transcript follows the default examples at normal speed. Changing an input updates the on-screen calculations, captions and timing. The optional appendix starts on its own clock.

## 00:00 · One request · What happens while an agent waits?

This is a teaching example. Bob’s request can arrive at 5.5 seconds. Only idle state can be reclaimed. A return at that instant takes precedence. Protection ending at that instant no longer applies. Another cache can be used if A is protected.

### 00:00 · Why does a tool call matter?

**Teaching example · Assumed inputs**

- **Goal** · Check invoice against order 42
- **Inputs** · $120 invoice and an order ID
- **Success** · Correct reply by 7.1 s

Alice handles invoices. Before paying $120, she asks an AI assistant to check what the company agreed to pay. The assistant must look up the purchase order. Another user, Bob, may need the same server while it waits. Can that delay Alice’s answer?

### 00:20 · What can Alice’s agent see?

**Teaching example · Assumed inputs**

- **User A** · Alice, an accounts clerk
- **Invoice** · $120, linked to order 42
- **Missing input** · The approved order amount
- **Time limit** · 7.1 s from the initial request

An agent is a program that calls a model, uses tools and then calls the model again. Alice supplied the invoice. The approved amount is still in a database, so a model cannot yet say whether the two match.

### 00:36 · The model asks for a record

**Teaching example · Assumed inputs**

- **Model input** · Invoice and Alice’s question
- **Model output** · Look up purchase order 42
- **Time on GPU** · 0 to 4 s

A graphics processor, or GPU, runs the model. At 4 seconds the model asks the agent to fetch order 42. That output is an instruction to a tool. Alice is still waiting for the answer.

### 00:51 · The server can serve Bob

**Teaching example · Assumed inputs**

- **Tool input** · Order ID 42
- **Lookup time** · 2 s
- **Return time** · 4 s + 2 s = 6 s

While the database looks up order 42, the GPU can work for Bob. It keeps Alice’s earlier calculations in memory, in a key–value or KV cache. We protect this cache for 1.2 seconds so the model can reuse its work when the order arrives.

### 01:09 · Keep or evict Alice’s cache?

**Teaching example · Assumed inputs**

- **Protection ends** · 4 s + 1.2 s = 5.2 s
- **Bob needs space** · No
- **Alice’s cache** · Still available

Nobody needs the space. Alice’s cache can stay even after its protection expires. Eviction frees memory. It does not erase the invoice from the agent’s records.

### 01:23 · The database returns $100

**Teaching example · Assumed inputs**

- **Tool output** · Order 42 was approved for $100
- **Rebuild cost** · 0 s
- **Model ready** · 6 s + 0 s = 6 s

Order 42 is for $100. The GPU still holds Alice’s state. It can reuse the earlier work and process just the new result. The final call can proceed at 6 seconds.

### 01:36 · What does Alice receive?

**Teaching example · Assumed inputs**

- **Reply** · Invoice exceeds order by $20
- **Total time** · 6 s + 1 s = 7 s
- **Deadline** · 7.1 s · met

The model compares $120 with $100 and reports a $20 discrepancy. We allow one second for this last call. At 7 seconds the answer is correct and meets the deadline. This is why we time the whole task.

### 01:53 · Where do the papers fit?

**Our analysis**

- **Before execution** · Choose steps, models and devices
- **Between calls** · Keep, move or rebuild state
- **Across requests** · Test and update decisions

Alice’s request gives us three questions. Which model and device should handle each step? What should happen to cached state while a tool runs? When more logs arrive, should the server change the policy it uses?

### 02:10 · What if Bob needs space at 5.5 s?

**Our teaching example**

- **Rebuild time** · 0 s → 0.3 s
- **Total time** · 7.0 s → 7.3 s

Both runs return the same $20 discrepancy. Only the second run gives Bob the cache space. Rebuilding Alice’s context costs 0.3 seconds, enough to miss the 7.1-second deadline.

### 02:24 · The five serving layers

**Our analysis · Layer map**

| Serving layer | CARTA | Murakkab | SymbioSys | AgentServeSim | ShadowSched | Relay R6 | RSI-Scale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1  Workflow | Mask text | Plan steps | Plan steps | — | — | — | — |
| 2  Control | Admit | Pick model | Pick model | Queue order | Pick server | Pick model | Route, admit |
| 3  Runtime | Check prefix | — | — | — | — | — | — |
| 4  KV state | Evict | — | — | Retain | — | Retain | — |
| 5  Hardware | — | Size pool | — | — | — | — | GPU roles |
| What changes | Predicted risk | Plan and pool | Task plan | Rule offline | Live weights | Estimates | Live code |

Start at the top with the work the agent asks for. Control selects requests and servers. The runtime executes the model. The cache holds prior work. Hardware supplies processors and memory. Read down CARTA’s column to see how a text edit reaches the cache.

### 02:45 · Related techniques

**Our analysis · Layer map**

| Layer | SKILL-DISCO | CPU study | Mosaic | OasisKV | EvoRoute | ShadowPrefill | Tandem | Gateway |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1  Workflow | Skills | — | — | — | — | — | — | — |
| 2  Control | — | Tool slots | — | — | Model | — | Queue | Model, site |
| 3  Runtime | — | — | Attention | Selection | — | Prefill | Reorder | — |
| 4  KV state | — | — | Split KV | Fetch KV | — | Warm KV | Reuse | Transfer |
| 5  Hardware | — | Cores | CPU, GPU | — | — | — | — | — |
| Key signal | History | Load | Heads | Query | Reward | Slack | Misses | Link speed |

Read across the KV state row. Mosaic splits stored data across processors. OasisKV fetches selected blocks. ShadowPrefill prepares state before a possible switch. They touch the same resource for different reasons. Select a paper name to follow its example.

See slide 2 in the evidence deck.  [CARTA](https://arxiv.org/abs/2612.14381v1) · [Murakkab](https://www.usenix.org/system/files/osdi26-chaudhry.pdf) · [SymbioSys](https://arxiv.org/abs/2612.32668v2) · [AgentServeSim](https://arxiv.org/abs/2606.09613v3) · [ShadowSched](https://arxiv.org/abs/2612.14428v1) · [RSI-Scale](https://arxiv.org/abs/2612.40527v1) · [SKILL-DISCO](https://aclanthology.org/2026.findings-emnlp.2260.pdf) · [Agent workloads](https://arxiv.org/abs/2609.19947) · [Mosaic](https://arxiv.org/abs/2605.07719v3) · [OasisKV](https://arxiv.org/abs/2608.08097v2) · [EvoRoute](https://arxiv.org/abs/2601.02695) · [SHADOWPREFILL](https://arxiv.org/abs/2611.13176) · [Tandem](https://arxiv.org/abs/2612.14344) · [Gateway](https://arxiv.org/abs/2609.06940)

## 03:07 · Murakkab · Which tool can move to the CPU?

This small version of Figure 12 uses assumed times. Code generation runs alongside video analysis. Detection and transcription run in sequence on the video path.

### 03:07 · Where should the tools run?

**Our teaching scenario**

- **Input** · A video and a problem
- **Decision** · Place each tool
- **Output** · A plan within the deadline

A teacher uploads a student’s video solution. The service must read the code, hear the explanation and check both against a reference. Graphics processors (GPUs) are scarce. Can the central processor (CPU) do some of this work in time?

### 03:26 · Check a student’s solution

**Our example · Paper method**

- **Input** · Problem and a video explanation
- **Deadline** · 30 seconds
- **Hardware** · Up to 6 GPUs and a CPU
- **Output** · Compare student and reference code

A teacher wants to check a student’s video against reference code. In this example Murakkab decides which video tools can run on the CPU while the service checks the answer within 30 seconds on at most 6 GPUs.

### 03:42 · Start two independent branches

**Our example · Paper method**

- **Code path** · Problem → Gemma → reference code
- **Video path** · Video → detection and speech → text
- **Join** · Compare both solutions

The paper runs code generation and video analysis in parallel. The model can start writing the reference before the student’s words are available. The final check has to wait for both branches.

### 03:57 · Look up the cost of each task

**Our example · Paper method**

- **Reference code** · 4 GPUs · 20 s
- **Object detection** · GPU 5 s · CPU 32 s
- **Speech to text** · GPU 4 s · CPU 14 s
- **Final check** · 3 s after both paths finish

Murakkab profiles each model on different devices. We use assumed times and run two video tools in sequence. OmDet finds objects and Whisper transcribes speech. The code path takes 20 seconds in all four trials.

### 04:14 · Give both tools a GPU

**Our example · Paper method**

- **GPUs needed** · 4 for code + 1 for each tool
- **Video path** · 5 + 4 = 9 s
- **Both ready** · Code finishes last at 20 s
- **Total time** · 20 + 3 = 23 s

With our timings, the video is ready after nine seconds. Its output waits another eleven seconds for the reference code. Adding three seconds for the comparison gives 23 seconds and uses six GPUs.

### 04:29 · Move only speech to the CPU

**Our example · Paper method**

- **GPUs needed** · 4 for code + 1 for detection
- **Video path** · 5 + 14 = 19 s
- **Both ready** · max(20, 19) = 20 s
- **Total time** · 23 s

In our second trial, running Whisper on the CPU makes the video path take 19 seconds. It still finishes by the time the code is ready. We save one GPU and the total stays at 23 seconds.

### 04:44 · Move only detection to the CPU

**Our example · Paper method**

- **GPUs needed** · 4 for code + 1 for speech
- **Video path** · 32 + 4 = 36 s
- **Both ready** · max(20, 36) = 36 s
- **Total time** · 39 s

Our third trial keeps Whisper on its GPU and moves OmDet to the CPU. This also uses five GPUs. The total is 39 seconds. Which tool moves matters because their CPU processing times can differ.

### 05:00 · Run both tools on the CPU

**Our example · Paper method**

- **GPUs needed** · Only the 4 used for code
- **Video path** · 32 + 14 = 46 s
- **Both ready** · max(20, 46) = 46 s
- **With final check** · 49 s · late

The fourth trial leaves all four GPUs for code. To reserve three seconds for the final check, both branches must finish by 27 seconds. With the current timings, this plan misses it by 19 seconds.

### 05:15 · Apply both constraints

**Our example · Paper method**

- **Both on GPU** · 6 GPUs · 23 s · fits
- **Speech on CPU** · 5 GPUs · 23 s · fits
- **Detector on CPU** · 5 GPUs · 39 s · late
- **Both on CPU** · 4 GPUs · 49 s · late

In this exercise, a plan needs at most 6 GPUs and must finish within 30 seconds. Apply both tests to each row. We have 2 feasible options. The fastest plan may ask for hardware we do not have.

### 05:31 · Pick a feasible placement

**Our example · Paper method**

- **First priority** · Fewer GPUs
- **Break ties** · Earlier completion
- **Placement** · Speech on CPU
- **Fastest allowed** · 23 s within the GPU budget

Our exercise chooses the feasible plan that uses the fewest GPUs. If two use the same number, we pick the faster one. The selected placement is “Speech on CPU” and requires 5 GPUs.

### 05:45 · What does the full planner add?

**Paper + our explanation**

- **Paper inputs** · Quality, demand and device profiles
- **Joint choices** · Workflow, models and replica counts
- **Routing** · Traffic fraction per replica
- **During bursts** · Scale out or replan earlier

The paper’s planner considers many requests together. It chooses model copies and a traffic split while balancing cost, quality and delay. Our four-way calculation isolates how moving one tool changes the completion time.

### 06:03 · Read the plan and the finish time

**Our example · Paper method**

- **OmDet** · GPU
- **Whisper** · CPU
- **Both ready** · Start checking at 20 s
- **Result** · 23 s · 7 s to spare

Using this placement, both solutions are ready at 20 seconds. The check finishes with 7 seconds to spare. This simulation computes the plan and timing. Grading an actual video would require running the models.

### 06:20 · When does one fewer GPU hurt?

**Paper + our explanation**

- **Paper, Fig. 12** · 30 s target · 6 GPUs initially
- **Met target** · Speech on CPU · 5 GPUs
- **Missed target** · Both tools on CPU · 4 GPUs
- **Try next** · Change CPU speech from 14 to 26 s

In the paper, OmDet occupied all CPU cores when both tools moved, and the plan ran late. In the default example, raise speech time from 14 to 26 seconds. Even the five-GPU plan now misses the 30-second deadline.

### 06:36 · What if speech takes longer?

**Our teaching example**

- **Speech on CPU** · 23 s → 34 s total
- **GPUs selected** · 5 → 6

We have six GPUs and a 30-second deadline. On the right, moving speech recognition to a CPU takes 5 + 26 + 3 = 34 seconds. Keeping both tools on GPUs is the only feasible plan among these four.

See slide 14 in the evidence deck.  [Murakkab](https://www.usenix.org/system/files/osdi26-chaudhry.pdf)

## 06:51 · SymbioSys · Which steps need a larger model?

Compare three offline plans from Figure 8 after the fact. The real system generates one plan with a language model. The waiting time and score loss are hypothetical.

### 06:51 · How much evidence is enough?

**Our teaching scenario**

- **Input** · A question about two labs
- **Decision** · Select steps and models
- **Output** · Two research dates

A reporter asks which of two labs opened first. The agent must find evidence for both dates before comparing them. A quick answer based on one source can be wrong. We will follow three ways to answer the same question.

### 07:09 · Which research lab opened first?

**Our example · Paper method**

- **Question** · Which of two labs opened first?
- **Document A** · Fictional lab A opened in 1978
- **Document B** · Fictional lab B opened in 1983
- **User preference** · A quick answer backed by evidence

Imagine a reporter who needs two opening dates before a deadline. The largest model has a long queue. SymbioSys must decide how much to search and which model can answer quickly without losing either source.

### 07:25 · Learn a reliable procedure first

**Paper + our explanation**

- **Offline input** · 20 training tasks per application
- **Initial workflow** · Search → read → answer
- **Teacher model** · Compare the trace with the answer
- **Example edit** · Search again if one date is missing

SymbioSys first studies past attempts on training tasks. A teacher model inspects intermediate results and compares the answer with a reference. In our example it could add a search when one date is missing.

### 07:41 · Keep alternatives worth testing

**Paper + our explanation**

- **Search tree** · Each edit creates a branch
- **First evaluation** · Keep the top three by quality
- **Repeat** · Two more runs per finalist
- **Stage 1 output** · Best mean across three runs

In the paper, each revised procedure becomes a branch in a search tree. The teacher can revisit other branches after a bad edit. It reruns the top three twice each and keeps the one with the highest three-run mean.

### 07:58 · Recreate model congestion

**Paper + our explanation**

- **Stage 2** · Send real background requests
- **Target slowdown** · Idle, about 2× and about 4×
- **Possible edits** · Steps, effort and model per step
- **Record** · Outputs, scores, time and cost

The researchers add traffic to busy models. The teacher tests changes to search depth, reasoning effort and model choice. The trace lets it see which changes delay an answer and which ones remove useful evidence.

### 08:15 · Compare three offline candidates

**Paper result**

- **All large** · 39 points · 109 s
- **Medium answer** · 40 points · 22.8 s
- **Medium and stop** · 42 points · 16 s
- **Reported unit** · Means across training tasks

Figure 8 reports three alternatives under heavy load on the large model. A medium model can write the answer once evidence is available. These are separate candidate means, so we do not add the three times together.

### 08:31 · Turn past runs into advice

**Paper + our explanation**

- **Paper threshold** · Mean score loss at most 0.05
- **Among survivors** · Compare utility for the user
- **Model abilities** · Which steps need a check?
- **Learned advice** · Use medium after gathering evidence

The paper keeps plans whose mean quality is close enough to the reference, then compares value to the user. From multiple load conditions the teacher learns when a smaller model is suitable and when to check its work.

### 08:48 · Write one plan for the live task

**Our example · Paper method**

- **Task** · Compare two opening dates
- **Gateway reports** · Model load and slowdown
- **Example plan** · Search → read → stop if ready
- **Output format** · JSON lists steps, inputs and models

For each new task, a planning model reads the question, the learned advice and current load. It writes one plan in JSON, a structured list of actions and dependencies. It skips the expensive offline search.

### 09:04 · Follow the evidence to the answer

**Our example · Paper method**

- **Read A** · Lab A opened in 1978
- **Read B** · Lab B opened in 1983
- **Compare** · 1978 comes before 1983
- **Answer** · Lab A opened five years earlier

In our successful example the executor passes search results to the reading step and then supplies both dates to the answer model. With both documents available, the model can subtract 1978 from 1983 and explain the five-year gap.

### 09:21 · What if the second source is lost?

**Our example · Paper method**

- **Failure example** · Stop after reading document A
- **Missing fact** · Opening year of lab B
- **Assumed loss** · 0 points
- **Early exit mean** · 42 − 0 = 42 points

One date alone cannot establish which lab opened first. To explore this failure, we subtract 0 points from the average early exit score. The slider sets a hypothetical loss across tasks, separate from the outcome of this one question.

### 09:39 · Change the medium model’s queue

**Our example · Paper method**

- **Extra wait** · 0 s per affected plan
- **All large** · 109 s, unchanged
- **Medium answer** · 22.8 + 0 = 22.8 s
- **Early exit** · 16 + 0 = 16 s

Suppose new traffic arrives after the plan is written. Our exercise adds 0 seconds to each option using the medium model. We hold the large-only plan at 109 seconds to isolate the effect of this queue.

### 09:55 · Which plan wins in hindsight?

**Our example · Paper method**

- **All large** · 39 pts · 109 s · pass
- **Medium answer** · 40 pts · 22.8 s · pass
- **Early exit** · 42 pts · 16 s · pass
- **Best afterwards** · Early exit

For this exercise, filter by a mean score of at least 39 and pick the fastest survivor. Early exit is still the fastest qualifying option. The live planner cannot see these future scores when it chooses the plan.

### 10:11 · Who loses when the mean improves?

**Paper + our explanation**

- **Paper, mid load** · Model and effort only · 63%, 33 s
- **Full adaptation** · Mean quality 66%, time 34 s
- **Open question** · Who lost essential evidence?
- **Next experiment** · Check timely answers on paired tasks

These are the paper’s separate medium-load results. To see who suffered under early exit, run both plans on the same tasks. Compare missing evidence and count correct answers delivered before each deadline.

### 10:27 · What if evidence is missing?

**Our teaching example**

- **Quality floor** · 39 points
- **Fastest valid plan** · 16 s → 22.8 s

The quality floor is 39. Missing a second source costs five points in this example, so the fastest plan now fails. We can identify the better plan after both runs. The live planner did not know the scores.

See slide 17 in the evidence deck.  [SymbioSys](https://arxiv.org/abs/2612.32668v2)

## 10:44 · CARTA · Which parts of a tool result can we drop?

This example simplifies Equation 1 and the prefix check. Costs are measured in equivalent input tokens. The calculation does not predict accuracy.

### 10:44 · Why keep an old error message?

**Our teaching scenario**

- **Input** · A failed software test
- **Decision** · Keep or hide an old log
- **Output** · A shorter or intact prompt

A programmer asks an agent to repair a failing test. Each time the agent asks its model what to do next, it sends earlier tool results again. A long error log costs time to read. Hiding it also has a cost if the model needs it later.

### 11:03 · Keep the old test log?

**Our example · Paper method**

- **Task** · Fix a bug and run the tests
- **Old tool output** · 212 tokens naming the failed line
- **Context cost** · 3,000 token equivalents

A developer asks a coding agent to fix a failing test. The agent reads the error and calls another tool. Each model call carries the old log again. CARTA decides whether to replace it with a short marker.

### 11:19 · Find the editable span

**Our example · Paper method**

- **Keep** · Task, replies and tool calls
- **Edit starts** · Cache unit 3 of the old input
- **Marker** · 12 tokens for omitted text
- **New tool result** · Keep in full

CARTA knows where each tool result starts and ends. In this example it marks the old failure log as a candidate. It keeps the task, the tool calls and the new result that will arrive next.

### 11:34 · Predict a second lookup

**Our example · Paper method**

- **Clues** · Age, tool type and prior repeats
- **Fetch again** · 10% probability
- **Remaining calls** · 4 model calls
- **Delay assumed** · Two calls before recovery

The paper trains a predictor on past runs of the same model. We set its output to 10%, the chance that the agent will fetch the log again if we hide it. We assume 4 more model calls.

### 11:49 · Count the repeated savings

**Our example · Paper method**

- **Per call** · 212 − 12 = 200 tokens
- **Calls left** · 4 calls
- **Potential saving** · 200 × 4 = 800 tokens

Replacing the log with the marker shortens one input by 200 tokens. Our estimate counts how often that shorter input would recur. Over 4 calls, the potential saving grows to 800 tokens.

### 12:03 · Price a second lookup

**Our example · Paper method**

- **Extra call** · 3,000 token equivalents
- **Log after return** · 212 × 2 = 424
- **Recovery cost** · 3,424 token equivalents
- **Expected cost** · 10% × 3,424 = 342.4

In our example a second lookup adds a full call. After two calls, the recovered log also adds 212 tokens to each remaining input. Weight this total by the lookup probability to get an expected cost of 342.4 tokens.

### 12:20 · Decide whether to plan an edit

**Our example · Paper method**

- **Potential saving** · 800 tokens
- **Expected cost** · 342.4 token equivalents
- **Break-even risk** · About 23.36%
- **Planned cut** · 200 tokens per input

The saving exceeds the cost, so CARTA proposes an edit. CARTA uses this planned cut of 200 tokens to estimate how many sessions will fit. For now, the stored history and the GPU cache stay intact.

### 12:35 · Can a fifth session enter?

**Our example · Paper method**

- **Budget** · 8,800 units · 2 active at 1,000 each
- **Idle A and B** · 2,800 + 3,000 = 5,800
- **Capacity** · 2 + 3,000 / 1,000 = 5
- **Whole sessions** · 5 · admit the fifth

We subtract the planned sizes of the two waiting sessions from the pool. Divide the rest by the average active size and add the two waiting sessions back. Equation 3 gives 5, so a fifth session may enter.

### 12:51 · Choose a cache to evict

**Our example · Paper method**

- **Private units** · 3,000 − 2×528 = 1,944
- **Score A** · (1944×1+200×8)/2800 ≈ 1.266
- **Score B** · 1944 × 0.85 / 3,000 ≈ 0.551
- **Free first** · A · 1,944 private units

Assume we later need space. Count only private units, times the wait of 1 s for A or 0.85 s for B. Add eight seconds of planned savings for A. Divide by the work to rebuild each input. A scores higher and goes first.

### 13:10 · Check the prefix on return

**Our example · Paper method**

- **Engine receives** · Full input and any proposed edit
- **Reusable start** · 2 × 528 = 1,056 tokens
- **First edit** · Would start in unit 3
- **Engine choice** · Use the marker

The first 2 cache units remain available through sharing. This reusable prefix ends before the planned change in unit 3. The engine keeps that prefix, inserts the marker and processes only the missing part.

### 13:26 · Make the two histories agree

**Our example · Paper method**

- **Engine reply** · Edit applied · length and hash
- **Agent history** · Update if length and hash match
- **Old input cost** · 2,800 token equivalents
- **Next addition** · Append the new tool result

CARTA reports the length and a fingerprint of the edited input. The agent reconstructs that input and checks both values before updating its history. This keeps the agent and the engine in sync for the next turn.

### 13:42 · Read the next model input

**Our example · Paper method**

- **Old log** · 12-token marker
- **Saved this call** · 200 tokens
- **Expected net** · 457.6 token equivalents
- **Failed line** · Other evidence remains

In this run the next call receives the shorter input. If the edit persists, the expected net saving after recovery costs is 457.6 tokens. We still need to run the tests to know whether the patch works.

### 13:58 · Can a missing clue go unnoticed?

**Paper + our explanation**

- **Only evidence** · No
- **In this example** · The clue remains available
- **Paper, Table 12** · 4.7 more repeats per 100 tool calls
- **Check next** · Patch success and repeated calls

The clue survives here. If the agent lost its only clue, it could fail without ever asking for it again. The paper saw more repeated calls with its 27B model. That count alone cannot tell us whether a patch works.

### 14:15 · When does masking cost more?

**Our teaching example**

- **Expected cost** · 342.4 → 1,027.2
- **Possible saving** · 800 tokens in both cases

Assume four remaining calls and two cached units. Masking saves 800 token equivalents. The expected recovery cost crosses that saving at a re-fetch probability near 23.4%.

See slide 9 in the evidence deck.  [CARTA](https://arxiv.org/abs/2612.14381v1)

## 14:29 · AgentServeSim · Will the cache survive a tool call?

Equations 2 and 7. The first call ends at 4 s. We assume one possible demand for space, another protected entry and a 0.3 s penalty for rebuilding the saved keys and values (KV).

### 14:29 · Why wait for a test runner?

**Our teaching scenario**

- **Input** · A request to repair code
- **Decision** · Protect or free memory
- **Output** · The time to finish the job

Recall Alice waiting for a database. Here a developer wants a verified repair. The agent proposes a code change, then a separate program runs tests. While it waits, a competing job needs memory. Can a simulator predict when the developer gets an answer?

### 14:50 · Follow one code repair

**Our example · Paper method**

- **Job A** · Fix a bug and run tests
- **Two calls** · Write patch → read test results
- **Tool** · Test runner
- **Goal** · Finish the entire job sooner

A coding agent writes a patch and waits for tests to run. Its second model call needs the same code. Should the server keep the results of the first computation in memory while the agent waits?

### 15:05 · Build a record for the job

**Our example · Paper method**

- **Trace** · Token counts and tool durations
- **Job state** · Call 1 ready, no service yet
- **Policy sees** · Current load and cache state
- **Hidden** · Future output size and tool time

A trace is a record of past execution. The simulator creates a state record for A. The policy cannot see future tool durations or output lengths, so it must estimate how long A will be away.

### 15:20 · Assign the first model call

**Our example · Paper method**

- **Placement** · One server in this example
- **Order** · Rank ready calls in the queue
- **Execution** · Group calls into a batch
- **Call 1 finishes** · Assume 4 s from arrival

The dispatcher chooses a server and assigns a priority. The simulator groups calls into a batch and estimates computing and communication time. We set the first finish time to 4 s to isolate what happens next.

### 15:36 · Start the tests and save state

**Our example · Paper method**

- **Clock** · 4 s
- **Job A** · Running → waiting for a tool
- **Prefix** · Keys and values for 40,000 tokens
- **Tool estimate** · 2 s

The model can serve other jobs while tests run. Its key and value tensors, or KV, store computations for earlier tokens. Keeping this shared beginning, called the prefix, can save work when A resumes.

### 15:52 · Weigh length against free space

**Our example · Paper method**

- **Length factor** · 40,000 ÷ 20,000 = 2
- **KV occupancy** · 80%
- **Space left** · 20%
- **Space factor** · max(0.3, 0.2) = 0.3

Equation 7 protects longer inputs for longer and shortens protection when memory fills up. The pool has 20% free space. The rule sets a floor of 0.3, so the space factor is 0.3.

### 16:06 · Set the protection deadline

**Our example · Paper method**

- **Expected gap** · 2 s
- **Duration** · 2 × 2 × 0.3 = 1.2 s
- **Expiry** · 4 + 1.2 = 5.2 s
- **Effect** · Changes eviction priority

Multiply the estimated tool duration by both factors. Protection expires at 5.2 s. Expiry only changes the order in which entries can lose space. The cache manager can still keep the entry.

### 16:22 · Calculate the return event

**Our example · Paper method**

- **Recorded gap** · 2 s, visible only to simulator
- **Return time** · 4 + 2 = 6 s
- **Space needed** · No
- **Event order** · No demand for space

The simulator now uses the recorded tool duration of 2 s. Adding it to the first finish time makes A ready to return at 6 s. In this example, a return takes priority if both events coincide.

### 16:37 · Reclaim space only on demand

**Our example · Paper method**

- **At 5.5 s** · No demand for space
- **Action** · No eviction
- **KV on return** · Available

No other request needs space. A keeps its prefix even if protection has already expired. Turn on pressure at 5.5 s and leave the other inputs unchanged to see whether eviction occurs.

### 16:52 · Learn from the completed tool

**Our example · Paper method**

- **Previous guess** · 2 s
- **Observed gap** · 2 s
- **Update** · 0.8 × 2 + 0.2 × 2
- **Next estimate** · 2 s

Only after the tool returns can the policy observe its duration. The rule in Appendix F gives 80% weight to the old estimate and 20% to this observation. It will use 2 s for the next prediction.

### 17:07 · Prepare the second call

**Our example · Paper method**

- **Return** · 6 s
- **Prefix** · Reuse saved KV
- **Extra time** · 0 ms
- **Prefix ready** · 6 s

Send A back to the same server. The prefix survives. A can reuse it immediately at 6 s. Processing the new test output and generating a response still take time.

### 17:21 · Compare complete jobs

**Paper simulation**

- **Example** · Prefix ready at 6 s
- **Excluded** · Further waiting and generation
- **Paper, Table 2** · Fixed 2 s → learned tool gaps
- **Mean job time** · 2,534.3 s → 2,522.7 s

The example ends when the prefix is ready. The paper simulated each job through its final model call. In a separate test, changing the retention rule reduced mean job completion time by about 0.5%.

### 17:36 · When does replay break down?

**Our analysis**

- **Recalculate** · Queue delays, returns and hits
- **Hold fixed** · Call lengths and tool records
- **New model** · Pass tests or retry?
- **Check** · Run both models on the same task

A change in cache policy can shift return times, which the simulator recomputes. But the old trace cannot tell us if a different model would fix the code on its first try. Run the new patch to find out.

### 17:52 · Does expiry force eviction?

**Our teaching example**

- **Protection ends** · 5.2 s in both runs
- **Ready again** · 6.0 s → 6.3 s

Protection ends at 5.2 seconds in both runs. Only the second run needs space before the agent returns. Treating expiration as immediate deletion would overstate latency in the first run.

See slide 21 in the evidence deck.  [AgentServeSim](https://arxiv.org/abs/2606.09613v3)

## 18:07 · OasisKV · Which blocks should reach the GPU?

Use only the Qwen3-8B results on AIME24 in Figure 11 and Table 2. K counts past blocks kept per key-value head. The score averages 32 attempts. We do not interpolate between settings.

### 18:07 · Which history does a token need?

**Our teaching scenario**

- **Input** · A long math solution
- **Decision** · Select stored blocks
- **Output** · A new token and a delay

An agent is solving a long math problem. To write the next piece of text, called a token, it may need an equation from the beginning. Its earlier attention data lives in host memory. Copying everything to the GPU for each token would take time.

### 18:26 · Continue a long calculation

**Our example · Paper data**

- **Task** · Generate the next math token
- **Model** · Qwen3-8B
- **Score target** · avg@32 ≥ 71 points
- **Compare** · Dense attention and three budgets

The model needs keys and values, or KV, from earlier tokens to continue a long solution. We want the fastest measured configuration with an AIME24 score of at least 71, averaged over 32 attempts.

### 18:41 · Filter the measured options

**Our example · Paper data**

- **Dense** · 76.04 points · pass
- **K = 192** · 76.67 points · pass
- **K = 128** · 75.52 points · pass
- **K = 64** · 71.67 points · pass

K counts past blocks per attention head on the GPU. A head reads part of the model’s context. This teaching rule accepts 4 of the four settings in Figure 11 and Table 2 using published averages.

### 18:56 · Choose a block budget

**Our example · Paper data**

- **Eligible** · Dense · 192 · 128 · 64
- **Best setting** · K = 64
- **Past tokens** · 64 × 16 = 1,024
- **Current block** · Up to 16 more tokens

With K set to 64, throughput is highest among the settings that pass. Each block holds 16 tokens, giving each head 1,024 past tokens. The GPU also keeps the block currently being written.

### 19:11 · Store the full input and summaries

**Paper + our explanation**

- **Remote memory** · All prompt KV
- **Host memory** · Fetched blocks and generated KV
- **Decode GPU** · 64 blocks per head + key summaries

Assume separate machines read the prompt and generate the answer. The first retains all prompt KV. The GPU generating the answer holds a subset plus the minimum and maximum key values for every block.

### 19:27 · Predict where the next token looks

**Our example · Paper method**

- **Inputs** · Current token and draft token
- **Shared data** · KV already on the GPU
- **Current output** · Attention for this step
- **Prediction** · Approximate next query

The main model processes the current token alongside a proposed next token. Both use the same cached KV. The draft yields a query, a vector that predicts which parts of the context the next token will need.

### 19:43 · Rank blocks for each head

**Our example · Paper method**

- **One dimension** · Query 2 · keys from 1 to 3
- **Summary** · Center 2 · radius 1
- **Block score** · 2×2 + 0.5×2×1 = 5
- **Two examples** · H0 wants AB · H1 wants GH

In one dimension, Equation 3 gives this block a score of 5. The full rule adds contributions across dimensions and query heads, then ranks the top 64 blocks. Follow one new block for each of two heads.

### 19:59 · Find the missing blocks

**Our example · Paper method**

- **New requests** · AB and GH
- **Already on host** · AB
- **Remote read** · All heads of block GH
- **Update limit** · Default 5% after initial load

Assume both blocks fit the update limit and neither is on the GPU. The host already has AB, so it fetches only GH from remote memory. Moving the whole block lets other heads reuse it later.

### 20:14 · Overlap copying with computation

**Our example · Paper method**

- **Host to GPU** · H0 slice of AB and H1 slice of GH
- **Replace** · Least recently used blocks
- **Wait point** · Just before each layer uses its KV
- **New state** · 64 blocks retained per head

The GPU copies just the slices each head needs and replaces the same number of old blocks. Copies overlap with current work. At the next step, each layer waits only for its own transfer to finish.

### 20:29 · Read the next token and the result

**Our example · Paper data**

- **Runtime output** · Context for next-token prediction
- **Threshold** · 71 points or higher
- **Lab choice** · K = 64
- **Reported result** · 71.67 points · 2.26× throughput

The model uses the updated KV to generate the next token and repeats the cycle. The paper reports 71.67 points and 2.26 times the throughput of dense vLLM for this setting. These are aggregate results.

### 20:45 · What if the next step needs more?

**Our analysis**

- **Suppose** · 20% of blocks must change
- **Per-step cap** · 5% by default
- **Shortfall** · At least 15 percentage points
- **Risk** · Missing evidence in the answer

Suppose a solution suddenly refers to a different equation. Even perfect predictions can exceed the transfer limit. To find why quality fell, test prediction errors separately from the cap on new blocks.

### 21:01 · Raise the score floor by five points

**Our comparison · Paper data**

- **Selected score** · 71.67 → 76.67
- **Speed vs. dense** · 2.26× → 1.51×

We apply two score floors to the four published settings. The fastest setting that clears 71 misses 76. At 77 none qualifies. This is a new comparison of sample means, not a guarantee for a future question.

See slide 37 in the evidence deck.  [OasisKV](https://arxiv.org/abs/2608.08097v2)

## 21:18 · Tandem · Which returning task runs first?

This lab ranks two jobs on one server. The lecture also explains how the router selects a server when B is already waiting and A returns.

### 21:18 · Who should resume first?

**Our teaching scenario**

- **Input** · Two returning coding jobs
- **Decision** · Pick a server and order
- **Output** · A queue and a waiting cost

Two coding agents return from tools. Each needs the next model call before it can continue. A router picks a server, then that server decides which call to start first. We will track how much earlier work each server can reuse.

### 21:36 · Two coding agents need a turn

**Our example · Paper method**

- **Program A** · Premium · resuming after a pause
- **Program B** · Standard · already waiting
- **Assumption** · Both servers X and Y have room
- **A’s weight** · 2×

Program A has finished a tool call and is ready to resume. Program B is already waiting on server X. We will follow two decisions, where the router sends A and which request that server runs first.

### 21:51 · Separate starts from resumptions

**Our example · Paper method**

- **This request** · A is ready to resume
- **Router interval** · Every 5 seconds
- **New programs** · Check total GPU memory demand
- **Active programs** · Return directly to prior server

The router considers paused programs ready to resume before new ones. A new program normally needs room alongside all started programs. An active program can send its next request straight to the same server.

### 22:08 · Count work missing on each GPU

**Our example · Paper method**

- **A’s prompt** · Assume 4,096 tokens
- **Cached on X** · 3,296 tokens
- **Missing on X** · 800 tokens
- **Missing on Y** · 2,800 tokens

Of A’s 4,096 tokens, X can immediately reuse 3,296. The other 800 need a copy or fresh computation. In our example, Y has 2,000 fewer cached tokens than X. Both servers have enough space.

### 22:23 · Predict the order on server X

**Our example · Paper method**

- **A on X** · 800 ÷ 2 = 400
- **B on X** · 300 ÷ 1 = 300
- **A first if** · A missing tokens < 600
- **Predicted order** · B → A

Divide the missing token count by each program’s service weight. A lower score earns an earlier turn. B has the lower score and goes first. Arrival order breaks ties, so A needs strictly fewer than 600 missing tokens to lead.

### 22:41 · Estimate work ahead and behind

**Our example · Paper method**

- **Ahead of A** · 300 tokens
- **Behind A** · 0 tokens
- **Possibly running** · min(256, 0) = 0
- **X score** · 300 + 0 + 800 = 1100

Weights determine queue order. Count all work ahead of A and up to one batch behind it because some work may already be running. Assume a 256-token batch limit. Add A’s own 800 missing tokens.

### 22:57 · Choose a server and reserve work

**Our example · Paper method**

- **Expected on X** · 1,100 tokens
- **Expected on Y** · 2,800 tokens · empty queue
- **Place on X** · 1,700 fewer tokens
- **Reservation** · A’s missing tokens and weight

Even with an empty queue, Y would require more work. The router reserves A’s place on X so later placements see this pending work. The reservation ends at the first output token or when the request ends.

### 23:13 · Recheck the queue before execution

**Our example · Paper method**

- **Server X** · Inspect current GPU cache
- **Assumption** · No change since placement
- **A score** · 400
- **B score** · 300

Before building a batch, X checks what its GPU still holds. Nothing changed in this example, so B leads. If another request had displaced a shared prefix, X could see a different order from the router.

### 23:29 · Restore context and update state

**Our example · Paper method**

- **First request** · B · 300 missing tokens
- **CPU cache hit** · Copy matching KV to the GPU
- **CPU cache miss** · Recompute the missing part
- **After the call** · Recheck any pending pause

A shared CPU cache can supply keys and values, or KV, even after a server change. The server recomputes only what is missing. If memory pressure has eased by the end of the call, it cancels a pending pause.

### 23:45 · Which request gets the first turn?

**Our example · Paper method**

- **Placement** · A → X
- **First in queue** · B · lower score
- **Next in queue** · A
- **Finish time** · Requires batch and output sizes

The router sends A to X. The server places B first in the queue. Both requests may fit in one batch, so the order alone cannot tell us when they finish. We need the available capacity and output lengths.

### 24:02 · Who waits longer for priority?

**Paper + our explanation**

- **Paper, Figure 9** · Equal weights → four to one
- **Premium maximum** · 77.6 min → 67.2 min
- **Standard maximum** · 76.3 min → 92.3 min
- **Population** · Finished within 180 minutes

In a separate experiment, the longest completed premium job got 13% faster while the longest standard job took 21% longer. These maxima exclude unfinished jobs. Check their elapsed time as well.

### 24:17 · What if A caches 400 more tokens?

**Our teaching example**

- **A’s score** · 400 → 200
- **B’s score** · 300 in both runs

A has weight two and B has weight one. B lacks 300 tokens. A goes first below 600 uncached tokens. At exactly 600 the scores tie, so B wins because it arrived first.

See slide 41 in the evidence deck.  [Tandem](https://arxiv.org/abs/2612.14344)

## 24:31 · ShadowSched · How can we test a router on live traffic?

Assume a current mean time to first token (TTFT) of 100 ms and a simulated candidate of 95 ms. Apply the 8% threshold in Section 4 with identical errors in every five-minute interval over six hours.

### 24:31 · Can we test a routing change?

**Our teaching scenario**

- **Input** · Questions about a contract
- **Decision** · Compare two routing rules
- **Output** · A recommendation to test

An employee wants a quick answer about a contract. Two servers run copies of the same model. The operator wants to try a new way to pick a server without delaying users. Simulated copies of the traffic let us compare the two rules first.

### 24:50 · Which copy should answer?

**Our example · Paper method**

- **Input** · A long question about a contract
- **Replica A** · Matching prefix, long queue
- **Replica B** · No prefix match, short queue
- **Metric** · Time to first token

A replica is a server running a copy of the same model. Replica A has read part of the contract but has a long queue. B can start sooner but must read the entire input. Which one returns the first token sooner?

### 25:07 · Record live traffic

**Paper + our explanation**

- **Gateway** · Arrival times and request lengths
- **Prefix matches** · Anonymized overlap between inputs
- **Engine** · Output lengths and observed delays
- **Example baseline** · Current mean of 100 ms

The gateway records arrivals, lengths and which inputs share a prefix. Time to first token, or TTFT, measures how long a user waits for the reply to begin. Assume the current policy averages 100 milliseconds.

### 25:23 · Shortlist a policy offline

**Paper + our explanation**

- **Adjust** · Weight of prefix hits and load
- **Replay** · Same past traffic on CPUs
- **Paper, Fig. 17** · 212 settings → 1 candidate
- **Next** · Check on new arrivals

A router that values a matching prefix might pick A. A router that penalizes waiting might pick B. In Figure 17 the authors replayed past traffic under 212 settings and kept one candidate for live validation.

### 25:40 · Send copies to two simulations

**Paper + our explanation**

- **Live server** · Current router serves the user
- **Simulation 1** · Current policy
- **Simulation 2** · Candidate policy
- **State** · Separate queues and cached prefixes

The live system still answers every user. A copy of each request also enters two simulations. Each simulated router updates its own queue and cache, so different choices today change what the next request sees.

### 25:56 · Check the current policy first

**Our example · Paper method**

- **Assumed live** · 100 ms
- **Simulation bias** · 0 ms
- **Simulated** · 100 ms
- **Absolute error** · 0 ms

First check whether the simulator can reproduce the policy already running. It predicts 100 ms for an observed value we set to 100 ms. The absolute error is 0 ms. No candidate measurements enter this check.

### 26:13 · Test six hours of predictions

**Our example · Paper method**

- **Window** · 72 intervals of five minutes
- **Each error** · Assume 0% throughout
- **Mean threshold** · At most 8%
- **Result** · Pass

Average the absolute percentage error of each five-minute mean over six hours. We assume the same 0% error in all 72 intervals. That meets the 8% limit, so the comparison can proceed.

### 26:27 · Compare both simulated policies

**Our example · Paper method**

- **Current** · 100 ms
- **Candidate** · 95 ms
- **Difference** · -5 ms
- **Recommendation** · Test the candidate live

Compare the current estimate of 100 ms with the candidate estimate of 95 ms. The candidate leads by 5 ms. Recommend a limited trial to verify the gain before moving all live traffic.

### 26:42 · Reveal the hidden candidate cost

**Our example · Paper method**

- **Simulated** · 95 ms
- **Assumed offset** · 0 ms
- **Hypothetical** · Candidate takes 95 ms
- **True ranking** · Candidate wins

We now reveal a value the router could not see. Suppose the candidate actually takes 95 ms. Compare it with the current 100 ms. This is an assumed outcome for the example, separate from the published trial.

### 26:59 · What did the choice cost?

**Our example · Paper method**

- **Predicted order** · Candidate wins
- **Assumed order** · Candidate wins
- **Decision** · Choose candidate
- **Loss vs. best** · 0 ms

Following the recommendation selects the candidate. The gap to the fastest option is 0 ms. Try a zero bias for the current policy and a candidate offset above 5 ms to reverse the ranking.

### 27:13 · A separate live trial

**Paper result**

- **Paper, Fig. 17** · Qwen-Plus short
- **12 h simulation** · Mean down 11%, p90 down 25%
- **24 h trial** · Two clusters per policy
- **Live TTFT** · Mean down 13%, p90 down 27%

In a separate live trial, engineers split four similar clusters into two groups. The candidate reduced mean time to first token by 13% and its 90th percentile, the delay met by nine out of ten requests, by 27%.

### 27:29 · Inspect bursts separately

**Paper result**

- **Paper, Fig. 21** · Different model, Qwen3.8-Max
- **Cache writes** · 5–17% failed
- **Burst error** · 48% even after calibration
- **Test** · Separate peak and full-window error

On another model, failed cache writes triggered extra computation and a growing queue. Even after calibration, the simulator missed the size of the spike by 48%. A good average over six hours can hide a short burst.

### 27:46 · Can a calibrated model misrank?

**Our teaching example**

- **Current error** · 0% in both runs
- **Loss if adopted** · 0 ms → 5 ms

The current policy takes 100 milliseconds and the simulator gets it right. It recommends a 95-millisecond candidate in both runs. A hidden cost of 10 milliseconds reverses the ranking only on the right.

See slide 26 in the evidence deck.  [ShadowSched](https://arxiv.org/abs/2612.14428v1)

## 28:02 · RSI-Scale · Can we change the policy during service?

Apply Equation 1 to two arrival orders. Assume the same ratios on fresh validation orders and an initial score of 1. Correct answer counts are hypothetical.

### 28:02 · Can we replace a rule safely?

**Our teaching scenario**

- **Input** · A burst of coding jobs
- **Decision** · Evaluate replacement code
- **Output** · Switch or keep the rule

A service launches several agents to solve a coding problem. Requests arrive in bursts as the agents finish tests. The operator wants to change how it admits and places work while earlier requests are still running. What happens to those users during a switch?

### 28:22 · How should we handle a burst?

**Our example · Paper method**

- **Example** · Generate several code solutions
- **Shared input** · Problem and repository notes
- **Later steps** · Separate tests and tool calls
- **Goal** · Generate more tokens per second

Several agents try to solve the same coding task. They start with the same long prompt but run different tests and return at different times. How many new jobs can the system admit while keeping room for returning agents?

### 28:39 · Record live decisions

**Paper + our explanation**

- **Observe** · Queue, cache space and server load
- **Place** · Session 1 → replica R2
- **Server role** · Read prompts or generate tokens
- **Log** · Observation, placement, completion

The current policy picks jobs from a queue and sends each to a replica, a server running a copy of the model. Session 1 goes to R2. The runtime records the actual placement so a future policy can reconstruct its state.

### 28:56 · Revise code while serving requests

**Paper + our explanation**

- **Fast control** · Adjust concurrency every 4–5 s
- **Policy search** · Inspect diagnostic logs
- **Possible change** · Short inputs first under pressure
- **Output** · New scheduling code to test

While the current policy serves requests, a separate language model reads diagnostics and revises the code. One candidate favors long prompts when memory is plentiful and short ones when the key and value cache fills up.

### 29:13 · Replay two arrival orders

**Our example · Paper method**

- **Fixed** · Call dependencies and token counts
- **Changed** · Arrival order and policy
- **CPU simulation** · Update queues and cached prefixes
- **Baseline** · Same order under a fixed policy

A policy can look fast because it got lucky with the arrival order. Replay the same tasks in two orders. Inside each task, preserve dependencies so the next model call still waits for the test result.

### 29:28 · Did the policy avoid hard work?

**Our example · Paper method**

- **Check** · Every arrival order
- **Steady state** · Ready calls ≥ number of replicas
- **Constraints** · Valid decisions and time limits
- **Example** · Assume all checks pass

A policy could look efficient by delaying expensive work. Before scoring it, check that enough runnable calls remain queued and that its decisions respect the execution rules. Here we assume both orders pass.

### 29:45 · Normalize the two output rates

**Our example · Paper method**

- **Example baseline** · 1,000 tokens per second per order
- **Order A** · 1,040 ÷ 1,000 = 1.04
- **Order B** · 1,090 ÷ 1,000 = 1.09
- **Worst ratio** · 1.04

After warmup, count output tokens over the same time window. Suppose the baseline emits 1,000 tokens per second in each order. The candidate reaches 104% of that rate in order A and 109% in order B.

### 30:00 · Can a gain hide a slowdown?

**Our example · Paper method**

- **Minimum** · 1.04
- **Equation 1** · Both at least 1 → geometric mean
- **Calculation** · √(1.04 × 1.09)
- **Score** · 1.065

Both orders meet the baseline. Multiply their ratios and take the square root. This gives a geometric mean of about 1.065, a way to reward gains that hold up across both arrival orders.

### 30:15 · Validate on unseen orders

**Our example · Paper method**

- **Fresh data** · Orders held out during search
- **Assume ratios** · 104% and 109% again
- **Best seed** · Assume a score of 1.000
- **Result** · Candidate passes

Test the frozen candidate on fresh orders for longer. Suppose the ratios stay the same. Both meet the baseline and the combined score beats 1, so the candidate can prepare for a switch.

### 30:30 · Rebuild the state from the log

**Paper + our explanation**

- **Status** · Start an isolated instance
- **Replay** · Session 1 went to R2
- **Candidate output** · Discard its new decisions
- **Live check** · Watch for errors and timeouts

Start an isolated copy of the candidate. Feed it the real placement on R2 to rebuild its state. Then give it live observations while ignoring its routing decisions.

### 30:43 · Keep active sessions in place

**Our example · Paper method**

- **Requirement** · Assume runtime checks pass
- **Switch** · Between policy calls
- **Session 1** · Current and next calls stay on R2
- **If it fails** · Restore the previous policy

Assume the runtime checks also pass. All routers switch together between decisions. An active call finishes on R2. Its next call also stays there to reuse the cached prefix.

### 30:58 · Does throughput predict quality?

**Our example · Paper method**

- **Throughput test** · Pass
- **Current policy** · 80 of 100 on time and correct
- **Candidate** · 81 of 100 on time and correct
- **Difference** · +1 tasks

The throughput test gives a pass. Separately, assume 80 timely correct answers for the current policy and 81 for the candidate out of 100 arrivals. Move the answer slider. The throughput score stays the same.

### 31:14 · What did the paper measure?

**Paper result**

- **Appendix Table 5** · Same gateway, 64 nodes
- **Fixed policy** · 12,437 tokens per second
- **Live updates** · 18,170 tokens per second
- **Next test** · Grade every arrival by its deadline

In the reported 64-node experiment, live updates raised output tokens per second by 46.1%. That rate alone cannot tell us how many more answers were correct. Grade all arrivals, including late and rejected tasks.

### 31:31 · What if only correctness changes?

**Our teaching example**

- **Throughput score** · About 1.125 in both cases
- **Same arrivals** · 100 tasks with 80 baseline wins

The two orders achieve 115% and 110% of baseline throughput in both cases. Both pass the speed check. With 80 timely correct answers today, the second candidate loses 12. These answer counts are hypothetical.

See slide 29 in the evidence deck.  [RSI-Scale](https://arxiv.org/abs/2612.40527v1)

## 31:48 · SKILL-DISCO · Can one call replace many browser actions?

### 31:48 · What can the browser repeat?

**Our teaching scenario**

- **Input** · Past successful posts
- **Decision** · Learn reusable actions
- **Output** · A callable browser skill

An agent repeatedly fills in the same website form. The message changes each time, but many clicks stay the same. Can prior successful visits teach it to post a new message with fewer model calls?

### 32:03 · Read successful posting sessions

**Our example · Paper method**

- **Example task** · Post a seminar announcement
- **Training data** · First 406 WebArena tasks
- **Trace** · Page, action, resulting page

Imagine an agent entering a title and message, choosing a forum, then posting. The system starts with successful sessions. For each action, it reads what the page showed before the action and what changed afterward.

### 32:20 · Separate repeated steps from inputs

**Our example · Paper method**

- **Common steps** · Open editor → fill fields → submit
- **Parameters** · Title, message and forum
- **Branch** · Add a link only if supplied

The posts differ in content but follow much the same sequence. The system groups repeated actions into a reusable procedure called a skill. Values that vary across tasks become inputs to the procedure.

### 32:36 · Bind steps to the current page

**Our example · Paper method**

- **Current state** · Ready to enter the title
- **Control name** · Title
- **Example field ID** · Old page 17 → current page 42
- **Action** · Enter seminar title in field 42

The model turns the procedure into code. Yesterday’s title field might have been number 17 and today’s might be 42. The code looks up the name on the current page and reads the page again after acting.

### 32:52 · Repair a skill that fails in tests

**Our example · Paper method**

- **Test example** · One success in four calls
- **Success rate** · 1 ÷ 4 = 25%
- **Trigger** · At least 3 calls and below 30%
- **Repair** · Up to three revisions

One success in four calls falls below the acceptance threshold. An unhandled error also triggers repair. The model reads the execution record, revises the code and runs the skill again to check the fix.

### 33:08 · Call once and perform several steps

**Our example · Paper method**

- **Fresh task** · Announce next week’s seminar
- **Skill returns** · Status, new page and action log
- **Paper result** · 10.9 → 8.5 model turns on average

A verified skill takes the new title and message, performs several browser actions and returns a record to the agent. In the WebArena evaluation, CodeAct agents using skills needed fewer model turns per task.

### 33:23 · Fewer turns can still cost more

**Paper + our explanation**

- **Test set** · Last 406 tasks · CodeAct
- **Mean input** · 75,962 → 85,649 tokens
- **Mean cost** · $0.1435 → $0.1606
- **Success rate** · 20.0% → 22.9%

In the same experiment, input length increased and mean inference cost rose 11.9% per task. To explain why, count the tokens used to describe skills, the browser actions and the tasks that actually succeeded.

See slide 33 in the evidence deck.  [SKILL-DISCO](https://aclanthology.org/2026.findings-emnlp.2260.pdf)

## 33:39 · Agent workloads · How many tools should run at once?

### 33:39 · Why can a GPU wait for a CPU?

**Our teaching scenario**

- **Input** · Three tools, two cores
- **Decision** · Limit concurrent tools
- **Output** · A time for the last result

A server uses CPU cores to run tools that agents call between model requests. A core can work on one computation at a time, yet a tool waiting for data may occupy no core. We compare two mixes of work before setting a limit.

### 33:56 · Three tool calls share two cores

**Our example · Paper method**

- **Example machine** · Two CPU cores
- **Arrivals** · Calls A, B and C
- **Compare** · No limit versus two active calls

Three agents call tools at almost the same time. Suppose they share a machine with two processor cores. We will compare letting all three calls start with a policy that caps active calls at the core count.

### 34:12 · Hold a slot until a tool returns

**Our example · Paper method**

- **Time zero** · A and B start · C waits
- **A returns** · One execution slot opens
- **Next state** · B and C are active

A tool can start only when a slot is available. When A finishes, C takes the free slot. Count active tools and busy CPU cores separately, since a tool can keep its slot while waiting for a response.

### 34:28 · Suppose every call needs the CPU

**Our example · Paper method**

- **A and B** · Both computing
- **Admit C too** · Three calls compete for two cores
- **Limit to two** · Reduce concurrent CPU demand

If every call keeps computing, starting C creates competition for the same two cores. Limiting concurrency may reduce that interference. To tell whether the policy helps, include the time C spent waiting.

### 34:44 · Suppose two calls wait for data

**Our example · Paper method**

- **Assumption** · A and B wait for the first 2 s
- **C needs** · 1 s of CPU time
- **Unrestricted** · C could finish at 1 s
- **Two slots** · C finishes no earlier than 3 s

Now suppose A and B spend two seconds waiting for external responses. They occupy both slots while the CPU sits idle. Without the cap, C could finish its one second of computation during that wait.

### 34:59 · One rule gives opposite outcomes

**Paper result**

- **Paper, Figure 5** · 0.5 requests/s · ReAct agents
- **Baseline** · Unlimited concurrent tool calls
- **HotpotQA** · Mean latency ≈ baseline ÷ 3.23
- **SWE-bench** · Mean latency = 2.76× baseline

The paper reports lower latency for HotpotQA and higher latency for SWE-bench when it caps active calls at the core count. These ratios measure mean end-to-end task latency in the study, separate from our two-core example.

### 35:16 · What if the task mix changes?

**Our analysis**

- **Record** · CPU time and external waits
- **Separate** · Queue delay and tool runtime
- **Test** · Fixed cores, different task mixes

The share of computation and external waiting can change throughout the day. Keep the CPU budget fixed and vary the mix of tasks. This would reveal when a fixed concurrency limit starts to hurt.

See slide 35 in the evidence deck.  [Agent workloads](https://arxiv.org/abs/2609.19947)

## 35:31 · Mosaic · Which attention heads need older tokens?

### 35:31 · Where is the useful evidence?

**Our teaching scenario**

- **Input** · A long document
- **Decision** · Split work across devices
- **Output** · One combined result

A reader asks for a number near the start of a long document. The model has several attention heads, parallel computations that look back at earlier tokens. Some need distant evidence, while others use recent text. The server must divide that work.

### 35:51 · Find a number in a long document

**Our example · Paper method**

- **Example question** · What amount appeared midway?
- **Example length** · 4,096 tokens
- **Work unit** · Attention head for the next token

Suppose a reader asks for a figure from the middle of a long document. Each attention head chooses how much weight to give earlier tokens. Some heads rely on recent words, while others need to look much further back.

### 36:08 · Keep frequent reads on the GPU

**Our example · Paper method**

- **GPU** · First 64 and latest 256 tokens
- **Total** · 64 + 256 = 320 tokens
- **CPU memory** · 4,096 − 320 = 3,776 tokens

The GPU stores attention keys and values, called KV, for the beginning and end of the document. The middle 3,776 tokens reside in CPU memory. Reading selected blocks can save repeated scans of the full document.

### 36:24 · Identify heads that search history

**Our example · Paper method**

- **Streaming head** · Use the GPU-resident range
- **Retrieval head** · Also search past blocks
- **Estimate** · Error and memory access cost
- **Choose** · Block size and budget per head

A predictor estimates which heads need older text. For each retrieval head the selector chooses a block size and how much to read. A larger budget can capture more evidence, at the cost of more memory traffic.

### 36:40 · Assign larger tasks first

**Our example · Paper method**

- **Work unit** · Heads sharing the same KV
- **Queue rule** · At least one retrieval head
- **Expected reads** · Example G1 > G2 > G3
- **Assignment** · GPU takes G1 · CPU takes G2

Query heads that share keys and values form a group. The scheduler puts groups with larger expected reads first in a common queue. The CPU and GPU each take one group. Whoever finishes first can take the next.

### 36:57 · Combine the two attention results

**Our example · Paper method**

- **GPU subset** · First and most recent tokens
- **Older text** · Selected middle blocks
- **Merged result** · Final output of each head

Assume the selected blocks contain the requested amount. The model combines their weighted attention result with the result for the tokens that stayed on the GPU. The combined output helps predict the next token.

### 37:14 · What if tools share those CPU cores?

**Our analysis**

- **Study setup** · One A100 GPU · batch of four
- **Sparse attention** · 20 CPU cores
- **Speed at 128K** · 3.4× Quest (16, 0.05)
- **Further test** · Measure delays under CPU sharing

The reported 128K result used 20 CPU cores for attention over selected blocks. If agent tools run on those cores too, measure both the delay between generated tokens and the time until each tool returns.

See slide 36 in the evidence deck.  [Mosaic](https://arxiv.org/abs/2605.07719v3)

## 37:29 · EvoRoute · How do past answers affect model choice?

### 37:29 · What can past answers teach us?

**Our teaching scenario**

- **Input** · A new request and history
- **Decision** · Choose a model
- **Output** · An answer and feedback

A service can send a request to any of several models. It sees the cost and quality of the selected answer. It usually never sees how the other models would have answered. How should it balance using past successes with trying alternatives?

### 37:48 · Pick a model for one step

**Our example · Paper method**

- **Example request** · Find third-quarter revenue
- **Current role** · File-reading agent
- **Models** · A, B and C
- **Decision** · Who handles the next step?

An agent finds a report, reads a table and then performs a calculation. Focus on the table-reading step. To choose a model, the router looks for earlier steps with similar instructions, roles or tool use.

### 38:04 · Retrieve evidence in three ways

**Our example · Paper method**

- **Same role** · Records 1, 2
- **Similar text** · Records 2, 3
- **Shared tool** · Records 3, 4
- **Union** · Records 1, 2, 3, 4

A past step qualifies if its agent role matches, its instructions are similar or it used a tool expected here. The router takes the union and removes duplicates. In this example, four distinct records remain.

### 38:20 · Remove clearly inferior choices

**Our example · Paper method**

- **Example means** · Quality · cost · delay
- **A** · 0.90 · 0.30 · 0.20
- **B** · 0.82 · 0.12 · 0.10
- **C** · 0.80 · 0.20 · 0.15

Compute each model’s averages over the relevant records. In this scaled example, B is better, cheaper and faster than C, so C drops out. A and B both stay because A scores higher but B is cheaper and faster.

### 38:37 · Sample uncertain outcomes

**Our example · Paper method**

- **Example weights** · One for each metric
- **Draw for A** · 0.92 − 0.28 − 0.19 = 0.45
- **Draw for B** · 0.80 − 0.13 − 0.14 = 0.53
- **This choice** · B

Thompson sampling draws plausible outcomes using the amount and variability of past evidence. In this separate example draw, quality minus cost and delay favors B. The next draw could favor A.

### 38:52 · Record what the selected model did

**Our example · Paper method**

- **Model B** · Example answer $12 million
- **Log** · Tool used and step success
- **Also record** · Cost, time and final correctness
- **Next query** · Search the updated history

B returns the revenue figure and the agent continues its calculation. The log records the model, tool, cost and time. Once the full task is graded, its outcome becomes evidence for future decisions.

### 39:07 · What if a model changes?

**Our analysis**

- **Paper, Table 3** · GAIA Level 1
- **Empty history** · 69.81%
- **Full method** · 83.02%
- **Further test** · Recovery after a model update

Starting with an empty history reduced the reported score by 13.21 percentage points. But what if a model update makes older records misleading? Compare recent and full histories on the same sequence of new tasks.

See slide 39 in the evidence deck.  [EvoRoute](https://arxiv.org/abs/2601.02695)

## 39:24 · SHADOWPREFILL · Can a second model prepare in advance?

### 39:24 · Can a verifier start early?

**Our teaching scenario**

- **Input** · A code review in progress
- **Decision** · Use spare GPU time
- **Output** · A partly prepared verifier

One model reviews a proposed code change. A second model may check the same text. Each needs its own cached computations. If the second model can start reading early, it may answer sooner, but the service could also waste that work.

### 39:43 · Prepare for a possible model switch

**Our example · Paper method**

- **Current call** · Model A reviews code
- **Shared text** · Assume 4,096 tokens
- **Next candidate** · Model B may check the patch

A reviews the code, and B might verify the patch next. Even when two models read identical text, their weights produce different attention keys and values, or KV. Could B prepare its own copy ahead of time?

### 39:59 · Queue background work on B

**Our example · Paper method**

- **A’s task** · Answer the current question
- **B’s task** · Read the shared prefix in advance
- **Waiting traffic** · Defer background work
- **Goal** · Less work when the model changes

While A answers, B can prefill the prefix, meaning it processes the shared text and stores KV. If regular calls are waiting or admission is blocked, B skips this background work for the current iteration.

### 40:14 · Set a budget for this iteration

**Our example · Paper method**

- **Example batch** · Ordinary requests only
- **Least slack** · Assume 3 ms to spare
- **Iteration cap** · Assume 2 ms
- **Allowed time** · At most the smaller value, 2 ms

The latency-aware variant checks the smallest margin before an active request would miss its target. Here the cap allows two extra milliseconds. B estimates how many tokens fit both that time and the free memory.

### 40:31 · Check how much survived the switch

**Our example · Paper method**

- **Next input** · 4,096 old + 512 new tokens
- **Ready on B** · Assume 3,072 tokens
- **Missing prefix** · 4,096 − 3,072 = 1,024
- **Tokens to read** · 1,024 + 512 = 1,536

The router now chooses B. It can reuse the 3,072 tokens already prepared. It reads the missing part of the old prompt and the new text, 1,536 tokens in all. Only an empty cache requires reading the whole input.

### 40:48 · Measure time to the first token

**Paper + our explanation**

- **Switch call** · B completes the prefix and replies
- **Paper, Table 5** · S7/Q72 · replay on 16 H100 GPUs
- **First token** · 65.9% less latency on switches

B uses whatever is ready without waiting for background work. In a separate test with Harvest, the fixed-credit variant, the reported delay to the first output token fell sharply for calls that changed models.

### 41:03 · Why did total time barely change?

**Paper result**

- **Switched model** · 13% of calls in this experiment
- **Same model** · 87% of calls
- **Main cost** · Generating the answer
- **Overall result** · Little change in model time per task

Only 13% of calls changed models in this experiment, and generating output took most of the time. Faster first tokens on those switches therefore had little effect on total model execution time per task.

See slide 40 in the evidence deck.  [SHADOWPREFILL](https://arxiv.org/abs/2611.13176)

## 41:19 · Unified AI Gateway · Where should a conversation resume?

### 41:19 · Where should a chat resume?

**Our teaching scenario**

- **Input** · A user changes location
- **Decision** · Compare model and site
- **Output** · A route and a startup time

A traveler continues a conversation on a new connection. A nearby server can respond quickly but lacks the saved context. A remote server already has it. The gateway must decide whether to move state, rebuild it or leave the conversation where it is.

### 41:38 · Resume a conversation on the move

**Our example · Paper method**

- **Request** · Summarize a document read earlier
- **Sites** · Device, nearby edge server, cloud
- **Example target** · First token within 200 ms
- **Saved context** · Previous conversation KV in cloud

A user moves to a new location and asks about an earlier document. Its cached attention keys and values, or KV, remain in the cloud. We will use assumed times and sizes to illustrate the gateway’s choices.

### 41:54 · Evaluate each model and site

**Our example · Paper method**

- **Small on-device** · Below the example quality target
- **Edge model A** · Same model and version as before
- **Cloud model A** · 220 ms expected · too slow
- **Options left** · Transfer KV or recompute at edge

The gateway checks quality, cost and latency for each model and site. In this example, the device misses the quality target and the cloud is too slow. We must check whether the edge model can use the saved context.

### 42:11 · Estimate transfer and setup time

**Our example · Paper method**

- **Verify** · Access, version and matching text
- **Example size** · 8 MB
- **Bandwidth** · 100 MB/s
- **Restore time** · 80 ms transfer + 20 ms setup

Assume the user can access the saved prefix and the model versions match. At 100 megabytes per second, copying 8 megabytes takes 80 milliseconds. Adding 20 milliseconds for connection and setup gives 100 milliseconds.

### 42:28 · Compare two ways to start at edge

**Our example · Paper method**

- **Transfer** · 100 + 30 = 130 ms
- **Recompute** · 150 + 30 = 180 ms
- **Target** · Both within 200 ms
- **Choice** · Transfer at equal cost and quality

Suppose reading the document again on the edge server takes 150 milliseconds. Each option needs another 30 milliseconds to produce a token. At equal cost and quality, transferring the cache saves 50 milliseconds.

### 42:45 · Send the request and plan ahead

**Our example · Paper method**

- **Decision** · Model A · edge · transfer cache
- **Result** · A reply using prior context
- **First token** · 130 ms expected
- **Next decision** · Where and how long to keep copies

The gateway sends the model, destination and cache action together. The edge server resumes the conversation. Available storage and the expected location of future requests influence which copies to keep.

### 43:01 · A slower link reverses the choice

**Our example · Paper method**

- **Change one input** · 100 → 40 MB/s
- **Transfer path** · 200 + 20 + 30 = 250 ms
- **Recompute path** · Still 180 ms
- **Paper evidence** · Eight simulated workload profiles

At 40 megabytes per second, transferring the same data misses the deadline. Only the link speed changed in this calculation. The paper’s eight analytical scenarios also need validation on mobile devices in service.

See slide 43 in the evidence deck.  [Gateway](https://arxiv.org/abs/2609.06940)

## 43:17 · Open questions · Which parts of a run must we repeat?

### 43:17 · What did the log capture?

**Our analysis · Proposed tests**

- **Chosen model** · Requested order 42
- **Alternative** · Never tried on this invoice
- **Unknown** · Which tool would it call?

Return to Alice’s invoice. The log records a lookup for order 42. A different model might pick the same record, ask for more detail or even read the wrong order ID. The old log cannot tell those outcomes apart.

### 43:34 · Which times can we reuse?

**Our analysis · Proposed tests**

- **Original call** · Ends at 4 s + 2 s lookup = 6 s
- **Slower call** · Ends at 7 s + 2 s lookup = 9 s
- **Assumption** · Same lookup and duration

Suppose only the model’s speed changes. A two-second lookup that starts at seven seconds returns at nine. We can reuse its duration, but we must recompute the queue and cache state that Alice sees at her new return time.

### 43:51 · Which actions must run again?

**Our analysis · Proposed tests**

- **Change** · Model, prompt or tool arguments
- **Path A** · Correct order, no retry
- **Path B** · Wrong order, a second lookup

A different order ID can create a new tool path. Run both candidates on a sample of the same invoices and compare the predicted change with the observed retries, completion times and verified answers.

### 44:06 · Who else loses time?

**Our analysis · Proposed tests**

- **New arrivals** · One more timely answer
- **Existing users** · Two fewer timely answers
- **Net change** · 1 − 2 = −1

Suppose admitting Bob helps him meet his deadline but displaces two other users. Counting only Bob suggests a benefit. Across all arrivals the server delivers one fewer timely answer. Compare users who share the resource as a group.

### 44:25 · Does the simulator rank correctly?

**Our analysis · Proposed tests**

- **Current** · Predicted and actual 100 ms
- **Candidate** · Predicted 95 ms, actual 105 ms
- **Loss** · 105 − 100 = 5 ms

In this constructed example the simulator predicts the current policy perfectly but chooses a slower replacement. Test some rejected candidates at random as well. Otherwise we cannot see good policies the simulator discarded.

### 44:42 · What counts as success?

**Our analysis · Proposed tests**

- **Denominator** · All arrivals, including refusals
- **Numerator** · Correct answers by the deadline
- **Also report** · Group delays and search cost

A system can generate more tokens or show the first token faster without solving more tasks. Count timely correct answers over every arrival. Also report the 99th percentile of delays in each user group and the GPU time spent searching.

### 45:01 · Design a fair test

**Our analysis · Proposed tests**

- **Hold fixed** · Initial state, arrivals, hardware
- **Change** · One policy decision at a time
- **Measure** · New paths and wrong rankings

The open question is where replay remains trustworthy. Separate the effect of changing the work an agent does from the effect of sharing memory. The Limits menu gives a concrete test for each paper.

See slide 44 in the evidence deck.  [Topic 26](https://news.microsoft.com/source/asia/2026/12/10/2027%EB%85%84-%EB%A7%88%EC%9D%B4%ED%81%AC%EB%A1%9C%EC%86%8C%ED%94%84%ED%8A%B8%EC%97%B0%EA%B5%AC%EC%86%8C%EC%99%80-%EA%B3%B5%EB%8F%99%EC%97%B0%EA%B5%AC%ED%98%91%EB%A0%A5%EC%9D%84-%EC%9C%84%ED%95%9C/?lang=ko) · [AgentServeSim](https://arxiv.org/abs/2606.09613v3) · [ShadowSched](https://arxiv.org/abs/2612.14428v1) · [RSI-Scale](https://arxiv.org/abs/2612.40527v1) · [EvoRoute](https://arxiv.org/abs/2601.02695) · [Gateway](https://arxiv.org/abs/2609.06940)

# Optional appendix

## 00:00 · Relay · How does one admission affect other users?

### 00:00 · Our R6 study · Who gets the GPU?

**Our experiment · R6 setup**

- **Two GPUs** · One 1.5B model and one 7B model
- **Existing users** · Two waiting for tools on each GPU
- **New user** · One GSM8K math task · 1,060 ms

In our unpublished R6 experiment, a fifth user asks a math question while four people wait for tools. Should we send it to the larger model if doing so might displace the saved work of two other users?

### 00:15 · Count the room on the 7B GPU

**Our experiment · R6 arithmetic**

- **Usable cache** · 239 of 240 blocks
- **Already held** · 94 + 94 = 188 blocks
- **Space left** · 239 − 188 = 51 blocks
- **New prompt** · 2,192 tokens ÷ 16 = 137 blocks

In our R6 setup the cache stores prior model computations in blocks. Each existing user holds 94 blocks. Only 51 remain free. At 16 tokens per block the incoming prompt needs 137 blocks.

### 00:30 · Find the missing 86 blocks

**Our illustration · R6 eviction**

- **Minimum to free** · 137 − 51 = 86 blocks
- **Keep A intact** · 94 blocks
- **Take from B** · 94 − 86 = 8 blocks left
- **New total** · 94 + 8 + 137 = 239 blocks

For illustration, take the entire shortfall from user B. The new request fits, but B must rebuild work on return. The arithmetic gives the minimum space required. It leaves open whose cache to evict.

### 00:46 · Count timely answers for all five

**Our experiment · R6 GPU**

- **Our R6 Table 1** · 48 groups · 1.5B → 7B
- **New users** · 20 → 31 correct on time · +11
- **Existing users** · 100 → 69 correct on time · −31
- **All 240 tasks** · 120 → 100 correct on time · −20

We measured deadlines from assignment and checked both the intermediate work and the final answer. Routing new users to 7B gained 11 timely answers for them but lost 31 for their peers. The group lost 20 overall.

### 01:03 · Does the loss survive a bigger pool?

**Our experiment · R6 GPU**

- **Our R6 subset** · 12 matched groups · 60 tasks
- **240 blocks** · 1.5B 32 · 7B 32 timely answers
- **512 blocks** · 1.5B 33 · 7B 39 timely answers
- **Caution** · We ran the larger pool later

We compared only the same 12 groups here. At 512 blocks existing users recorded 31 timely answers under either route. The 7B route led by six overall. The runs occurred at different times, so other conditions may have changed too.

### 01:21 · Our R14 study · Reads and writes

**Our experiment · R14 GPU**

- **GPU measurement** · One A40 · 6,144 synthetic tokens
- **336 MiB read** · 17.845 → 31.927 ms
- **With computation** · Sequential total 68.786 ms
- **With overlap** · Combined total 39.777 ms

Our separate R14 GPU experiment measured a slower read when writes competed for bandwidth. Yet overlapping transfers with computation reduced total time. The timing of one copy cannot predict the time for the whole task.

### 01:38 · Our R14 simulation · Who waits?

**Our simulation · R14**

- **TraceBench** · Arrival gaps ÷ 8 · 1.1× solo time
- **Tokens 2K** · 3,949 admitted · 3,844 on time
- **Pair** · 3,230 admitted · 3,219 on time
- **Return wait p99** · 0.613 s → 0.259 s

Our simulation set deadlines at 1.1 times each task’s solo runtime. Pair admitted fewer tasks. The 99th percentile of their return wait fell, yet across all 5,000 arrivals Pair finished 625 fewer tasks on time.

See slide 49 in the evidence deck.

## 01:55 · NetGenie · How should a video call respond to congestion?

### 01:55 · How much video can we send?

**Paper + teaching example**

- **Input** · Congestion signals in a WebRTC call
- **Output** · Video bits to send per second
- **Search budget** · Up to 1,200 conversations with an AI

Imagine two callers who want sharp video without long pauses. A stream that sends too many bits can congest the link. NetGenie searches for useful signs of congestion and a rule that sets the sending rate.

### 02:11 · Test rules on the same signals

**Paper + teaching example**

- **Hold fixed** · Signals that describe congestion
- **Change** · How each signal affects the rate
- **Record** · Call history and perceived quality

In the paper’s inner loop, every rule sees the same set of signals. Only the rule for raising or lowering the rate changes. The system records which choices improve the quality of the call.

### 02:26 · Choose which signals to keep

**Paper + teaching example**

- **Outer loop** · Combine results from several rules
- **Reference** · Known capacity in the simulated link
- **Next trial** · Retest rules on the revised signals

The outer loop compares the recorded signals with the capacity available in the network simulation. It passes a revised set of signals back to the inner loop, which tests new rules using those signals.

### 02:41 · Compare average call quality

**Paper + teaching example**

- **Figure 9a** · Mean quality of experience, or QoE
- **Change both** · 1,200 conversations · QoE 0.23
- **Nested loops** · 513 conversations · QoE 0.50

In Figure 9a, changing signals and rules together gave a mean quality score of 0.23 after 1,200 conversations. Searching in two loops reached 0.50 after 513 conversations under the same search limit.

### 02:56 · What would another model say?

**Our analysis · Transfer test**

- **Network study** · Link capacity known in simulation
- **Agent log** · Only the chosen answer is visible
- **Proposed test** · Sample and score other models

To apply this idea to model selection, we need a way to check decisions. An agent log usually lacks the answer an unchosen model would have given. A useful follow-up would run other models on a sample of tasks.

See slide 53 in the evidence deck.  [NetGenie](https://arxiv.org/abs/2612.15033)

## 03:12 · LUMINA · How can we compare GPU designs?

### 03:12 · Can a smaller chip run faster?

**Paper + teaching example**

- **Reference chip** · A100
- **Workload** · One GPT-3 layer · 16-bit floats
- **Batch** · 8 inputs of 2,048 tokens
- **Tensor split** · 8 parallel partitions

A chip designer wants to reduce both chip area and the time to run a model layer. LUMINA uses a language model to choose which designs to simulate. The study fixes one GPT-3 layer and uses the A100 as its reference.

### 03:29 · Find the bottleneck

**Paper + teaching example**

- **Model reads** · Simulator code and sensitivity data
- **Test** · Vary one resource budget
- **Intermediate** · A bottleneck and a proposed change

Suppose increasing one resource hardly changes the runtime. That offers little reason to add more of it. LUMINA reads how each resource affects performance and uses the simulator code to propose a design change.

### 03:46 · Check each design in a simulator

**Paper + teaching example**

- **Evaluator** · LLMCompass chip simulator
- **Estimates** · Latency and chip area
- **Feedback** · Update the rule after a mismatch

The paper runs each proposed design in LLMCompass. If removing the suspected bottleneck saves less time than expected, the model uses that mismatch to revise how it picks the next candidate.

### 04:00 · Count designs that improve both

**Paper + teaching example**

- **Evaluation time** · About a week for 20 candidates
- **Beat A100** · 6 of 20 on both measures
- **Separate model** · 17.5× search sample efficiency

Six of the 20 simulated designs reduced both latency and area relative to the A100. A separate study with a simpler performance model reported a 17.5-fold gain in how efficiently the search found good designs.

### 04:16 · Will the ranking hold?

**Our analysis · Transfer test**

- **Current evidence** · One layer in a simulator
- **Vary next** · Input length and batch size
- **Cross-check** · Independent model and hardware

A longer input can make a different resource scarce. A follow-up would test the same designs across workloads, check their ranking with an independent cost model and validate the predictions on real hardware.

See slide 54 in the evidence deck.  [LUMINA](https://arxiv.org/html/2603.05904v1)

## 04:31 · OptiFlow · When should each GPU send data?

### 04:31 · Give every GPU the full input

**Paper + teaching example**

- **Operation** · All-Gather on 32 A100 GPUs
- **Before** · Each GPU owns a different chunk
- **After** · Every GPU has all chunks

A team running a model across many GPUs needs every device to see the full input. Each starts with only one piece. This exchange is called All-Gather. OptiFlow searches for a faster way to move the pieces.

### 04:48 · Plan where each chunk goes

**Paper + teaching example**

- **Model output** · Transfers in a specialized language
- **Example hop 1** · A sends its chunk to B
- **Example hop 2** · B forwards that chunk to C

Suppose a chunk travels from A to C through B. The language model describes which device sends each chunk to which destination. In the paper, a separate scheduler decides when each transfer may begin.

### 05:04 · Wait until the sender has the data

**Paper + teaching example**

- **Dependency** · A must send to B first
- **Ready to send** · B can now forward to C
- **Scheduler** · Order transfers by their dependencies

In our example B must receive the chunk before it can forward it. OptiFlow orders transfers to honor such dependencies. Hardware timings guide the next proposal while the model weights remain fixed.

### 05:19 · Read each best case separately

**Paper + teaching example**

- **Against NCCL** · Up to 3.75× faster
- **Against TACCL** · Up to 5.12× faster
- **Against TE-CCL** · Up to 3.28× faster

The authors report a peak speedup of 3.75 times over NCCL, a communication library. Each row shows the largest gain against one alternative. Different configurations can produce those peaks.

### 05:34 · How often will this schedule run?

**Our analysis · Transfer test**

- **Upfront cost** · Time spent searching for a schedule
- **Accumulated gain** · Time saved per use × uses
- **Proposed test** · Fix topology and message size

If the hardware layout changes frequently, repeated searches may consume the time saved by faster communication. A follow-up would count how often a schedule must run to recover its search cost.

See slide 55 in the evidence deck.  [OptiFlow](https://www.microsoft.com/en-us/research/publication/optiflow-towards-llm-driven-optimization-of-collective-communication-algorithms/)

## 05:49 · Tutel · What if one expert gets more work?

### 05:49 · Which expert has the most work?

**Paper + teaching example**

- **Input** · An image batch in SwinV2-MoE
- **Router output** · Token count for each expert
- **Potential delay** · One expert receives most tokens

An image service uses a mixture of experts, a model whose router sends each input token to a specialized network. A busy expert can delay the entire batch. Tutel checks how many tokens each expert receives before assigning work.

### 06:07 · Adapt to this batch

**Paper + teaching example**

- **Adjust** · Parallel work and pipeline stages
- **Keep fixed** · How tensors are laid out
- **Execute** · Run the selected expert schedule

An expert with many tokens may still be working after the rest finish. Tutel changes how work runs in parallel and how stages overlap while keeping the layout of the underlying data arrays fixed.

### 06:21 · Count images processed per second

**Paper + teaching example**

- **Table 7** · Fairseq → Tutel
- **64 GPUs** · 429 → 835 images/s · 1.95×
- **128 GPUs** · 375 → 792 images/s · 2.11×

The paper compares the two systems at each device count. With 64 GPUs, throughput rises from 429 to 835 images per second. The 2.11-fold gain uses the Fairseq result on 128 GPUs as its denominator.

### 06:37 · How much came from scheduling?

**Our analysis · Transfer test**

- **System change** · Faster communication also included
- **Separate 5.75×** · One expert layer on 2,048 A100s
- **Proposed test** · Hold communication code fixed

The full system also changes communication code. To isolate scheduling, keep that code fixed and vary only the schedule. The separate 5.75-fold result covers just one layer and leaves the full inference gain open.

See slide 56 in the evidence deck.  [Tutel](https://proceedings.mlsys.org/paper_files/paper/2023/file/5616d34cf8ff73942cfd5aa922842556-Paper-mlsys2023.pdf)

## 06:53 · SuperBench · How much testing is enough?

### 06:53 · How much testing can we afford?

**Paper + teaching example**

- **Study** · 30-day simulation
- **No tests** · 0 hours · 11.59 h between incidents
- **All tests** · 100.40 hours of testing per node

A cluster operator needs to find failing GPUs while keeping machines available for jobs. In the paper’s simulation, testing every item takes 100.40 hours per machine. SuperBench decides which tests deserve that time.

### 07:10 · Select tests and inspect results

**Paper + teaching example**

- **Selector** · Compare risk and test cost per node
- **Selected tests** · 7.96 hours per node
- **Validator** · Compare readings to learned limits

SuperBench first weighs each machine’s risk against the time needed for each test. The validator then compares the measurements with thresholds learned from earlier data to decide whether a result looks abnormal.

### 07:26 · Compare the time between failures

**Paper + teaching example**

- **No tests** · 11.59 hours
- **All tests** · 236.26 hours
- **Selected tests** · 262.05 hours
- **Relative to** · 22.61× no tests · 1.11× all tests

The simulation reports a mean gap of 262.05 hours between incidents under selective testing. That is 22.61 times the gap with no tests. Compared with full testing, the ratio is only 1.11.

### 07:41 · Why did the incident count rise?

**Our analysis · Transfer test**

- **Assumption** · Full testing catches every fault
- **Selected tests** · 4.79 incidents on average
- **Versus all tests** · 0.16 more incidents
- **Proposed test** · Match uptime and inject new faults

A machine that spends less time in testing can run long enough to accumulate more incidents despite a longer gap between them. A fair follow-up would match operating hours and compare detection of previously unseen faults.

See slide 57 in the evidence deck.  [SuperBench](https://www.usenix.org/system/files/atc24-xiong.pdf)

## 07:57 · ClickNP · How does a packet filter run?

### 07:57 · Split a packet filter into stages

**Paper + teaching example**

- **Input** · Packets on a 40 Gbps link
- **Program** · Modules written in a C-like language
- **Example** · Read header → check rule → forward

A network operator wants to filter packets as fast as they arrive. ClickNP lets the operator express the filter in small modules. In our example, the first module reads an address and the next checks a rule.

### 08:14 · Overlap consecutive packets

**Paper + teaching example**

- **Compile to** · A pipeline on a programmable chip
- **First packet** · Check its address against a rule
- **Next packet** · Read its header at the same time

ClickNP compiles the modules for an FPGA, a chip whose circuits can be reconfigured. In our example the first stage reads the next packet while the second checks the previous one. Both stages stay busy.

### 08:29 · Can the filter keep up?

**Paper + teaching example**

- **Test condition** · Different packet sizes
- **Prototype** · Sustained the 40 Gbps line rate

Smaller packets mean more packets to process for the same number of bits per second. The authors report that the prototype kept up with a 40-gigabit-per-second link across the packet sizes they tested.

### 08:45 · What if rules change often?

**Our analysis · Transfer test**

- **Agent hypothesis** · Frequent updates may erase savings
- **Extra work** · Reconfiguration and host updates
- **Proposed test** · Vary the time between rule changes

An agent scheduler might change policies frequently. We could run identical rules on a CPU and an FPGA, vary the update interval and count both reconfiguration and state updates in the time per decision.

See slide 58 in the evidence deck.  [ClickNP](https://www.microsoft.com/en-us/research/publication/clicknp-highly-flexible-high-performance-network-processing-reconfigurable-hardware/)

## 09:00 · KV-Direct · Where should a lookup execute?

### 09:00 · Look up a value by its key

**Paper + teaching example**

- **Service** · In-memory key-value store
- **Example request** · Find shipping status for order 7
- **Handler** · A programmable network card

A customer wants the shipping status of order 7. In this illustration the order number is a key and its status is a value. KV-Direct lets a network card handle this lookup to remove work from the server CPU.

### 09:16 · Read the value from host memory

**Paper + teaching example**

- **Received** · The requested key
- **Memory path** · Network card → PCIe → host memory
- **Reply** · Return the value for that key

The card reaches the server’s main memory over PCIe, the link connecting devices to the host. It reads the matching value and returns it. KV-Direct can overlap memory accesses from several lookups.

### 09:31 · Separate card and server totals

**Paper + teaching example**

- **One card** · Up to 180 million operations/s
- **Ten cards** · 1.22 billion operations/s in total

The authors report a peak of 180 million operations per second for one card. Ten cards in one server delivered 1.22 billion operations per second in aggregate. Scaling comparisons require matching operation sizes and load.

### 09:49 · Would this help an attention cache?

**Our analysis · Transfer test**

- **Model cache** · Keys and values used by attention
- **Vary next** · Size of each restored block
- **Measure** · Bytes/s and 99th percentile wait

A language model may move far more data when restoring an attention cache than a database moves for a small lookup. A follow-up would fix PCIe bandwidth and compare transfer volume and return delays at different block sizes.

See slide 59 in the evidence deck.  [KV-Direct](https://www.microsoft.com/en-us/research/publication/kv-direct-high-performance-memory-key-value-store-programmable-nic/)

## 10:05 · NetKernel · Can gateways share processor cores?

### 10:05 · Three gateways reserve CPU cores

**Paper + teaching example**

- **Input** · Traffic from three real gateways
- **Original design** · One network stack per virtual machine
- **Peak reservation** · 3 × 4 = 12 cores

An operator runs three gateways that relay application traffic. Each needs four CPU cores at its busiest time. If those peaks occur at different times, can NetKernel share the networking work and reserve fewer cores?

### 10:22 · Move network work into one pool

**Paper + teaching example**

- **Applications** · 1 core per machine · 3 in total
- **Shared TCP** · 5 cores for network processing
- **CoreEngine** · 1 additional core

NetKernel moves TCP, the protocol that manages reliable data delivery, into a shared network module. In the paper’s example each virtual machine keeps one application core. The rest of the work serves all three gateways.

### 10:39 · Count cores on the same traffic

**Paper + teaching example**

- **Shared portion** · 5 + 1 = 6 cores
- **New total** · 3 application + 6 shared = 9 cores
- **Reduction** · (12 − 9) / 12 = 25%

Figure 8 replays recorded traffic. The shared stack and its coordinator use six cores. Adding the three application cores gives nine in total. Compared with the twelve cores reserved before, the operator saves three cores, or 25%.

### 10:58 · What if all three peak together?

**Our analysis · Transfer test**

- **Hypothesis** · Less spare capacity to share
- **Hold fixed** · Traffic volume and total CPU cores
- **Proposed test** · Shift peaks and compare tail delays

If bursts arrive together, each gateway may need its full share at once. To test that hypothesis, shift only the timing of each recorded stream and compare the 99th percentile delay under shared and separate processing.

See slide 60 in the evidence deck.  [NetKernel](https://www.usenix.org/system/files/atc20-niu_0.pdf#page=11)

## 11:14 · SmartSwitch · Which actions can a policy change?

### 11:14 · Which operations can a rule change?

**Paper + teaching example**

- **Input** · Packets for a network service
- **Specification** · Permitted actions written in P4
- **Execution** · A fixed sequence of DASH stages

A cloud operator needs to change how a switch treats traffic without losing speed. SmartSwitch uses P4, a language for describing packet processing, to define which actions can run inside a fixed sequence of stages.

### 11:30 · Process a packet on one switch

**Paper + teaching example**

- **Hardware** · A single T1 switch
- **Devices** · Network and data processing units
- **Execution** · Run allowed actions in stage order

In the paper’s design, one switch combines network and data processing units. Packets pass through the stages in order. The operations available at each stage determine which policies fit this hardware path.

### 11:46 · Read the two hardware results

**Paper + teaching example**

- **Deployment** · Azure network services
- **Throughput** · 1.53 Tbps
- **Power efficiency** · About 1.8× the previous generation

The authors report a throughput of 1.53 trillion bits per second for network services in Azure. The separate 1.8-fold comparison describes how much work the switch handles per unit of power relative to the previous generation.

### 12:03 · Where do exceptions go?

**Our analysis · Transfer test**

- **Proposed use** · Limit changes to approved operations
- **Exception** · A request needs an unsupported action
- **Measure** · Exception frequency and delay

For a scheduler that generates new rules, we could limit the state and operations that each rule can change. The next test would vary how often requests need special handling and measure the resulting delay.

See slide 61 in the evidence deck.  [SmartSwitch](https://www.usenix.org/conference/nsdi26/presentation/wu-shaofeng)

## 12:19 · Forerunner · When is a previous result reusable?

### 12:19 · A transaction arrives early

**Paper + teaching example**

- **Study** · 13 million Ethereum transactions
- **Timing** · Before the final order is agreed
- **Unknown** · State when execution begins

A transaction processor wants to use the time before the network agrees on an order. Earlier transactions might change the state it reads. Forerunner tries several possible states and decides later which work can be reused.

### 12:36 · Save the conditions for reuse

**Paper + teaching example**

- **Before agreement** · Execute against possible states
- **Save** · Path, conditions and partial results
- **After agreement** · Compare the actual state with each

Forerunner records each execution path with its intermediate results and the conditions that make them valid. After the order is known, it checks the actual state and reuses a path only if its conditions hold.

### 12:52 · Compare early and overall results

**Paper + teaching example**

- **Seen early** · 95.71% of transactions
- **Early subset** · Mean speedup of 8.39×
- **All transactions** · Mean speedup of 6.06×

The study reports an average speedup of 8.39 times among transactions observed early. Including those that arrived too late for advance work brings the overall speedup to 6.06 times. The two averages cover different groups.

### 13:09 · Could an agent reuse a search?

**Our analysis · Transfer test**

- **Example** · Repeat the same document search
- **Check first** · Document version and task context
- **Measure** · Incorrect reuse and checking cost

An agent may repeat a query after a source document changes. To test whether the idea transfers, vary the document version and conversation history. Measure both the cost of validation and the rate of incorrect reuse.

See slide 62 in the evidence deck.  [Forerunner](https://www.microsoft.com/en-us/research/publication/forerunner-constraint-based-speculative-transaction-execution-for-ethereum/)

## 13:26 · EpiCoder · Which training data improves code?

### 13:26 · Turn program features into a tree

**Paper + teaching example**

- **Input** · Source code from existing programs
- **Example task** · Process a list of jobs
- **Subtasks** · Read, sort and return requests

A team training a coding assistant wants exercises of different difficulty. EpiCoder extracts a hierarchy of features from programs. For example, processing a job list can involve reading requests, sorting them and returning the result.

### 13:44 · Generate exercises from subtrees

**Paper + teaching example**

- **Breadth** · Include more operations in one task
- **Depth** · Include more detailed substeps
- **Output** · Training problems of different scope

Our first exercise might require sorting alone. A larger subtree could also require input checks and output formatting. EpiCoder varies the breadth and depth of these subtrees to generate new training problems.

### 14:00 · The ranking flips across tests

**Paper + teaching example**

- **Comparison** · Qwen2.5-Coder → EpiCoder
- **Hard Complete** · 20.3% → 27.7%
- **HumanEval+** · 84.1% → 82.3%
- **Metric** · First-try success · both models 7B

The paper scores the first program each model generates. EpiCoder leads by 7.4 percentage points on BigCodeBench-Hard Complete but trails by 1.8 on HumanEval+. The choice of test suite changes which model wins.

### 14:17 · How should we test scheduler code?

**Our analysis · Transfer test**

- **Proposed test** · Enforce a new memory budget
- **Failure case** · Restore the last working policy
- **Compare** · Violations at equal token budgets

A general coding score leaves open whether a generated scheduler respects a new memory limit. A follow-up could give each model the same number of output tokens, trigger policy failures and check recovery and memory use.

See slide 63 in the evidence deck.  [EpiCoder](https://arxiv.org/html/2501.04694v3)
