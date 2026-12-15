# Research Paper Presentation

**Paper:** SentryBench: A Cost-Sensitive Benchmark for Adversarial Robustness of Tool-Using LLM Agents in Public-Safety Deployments
**Authors:** Md Abu Yusuf, Oyshi Tabassum Aditi, Md Faysal Hosain Mazed
**Published:** 27 October 2026 (arXiv, version 1)
**Link:** https://arxiv.org/abs/2610.34535

## Introduction

My paper is about the safety of LLM agents that use tools. I chose it because my own project is an agent with tools and guardrails, so I can connect the paper to my work.

## 1. What problem does the paper address?

- LLM agents are now connected to tools with high stakes. In the paper, the tools can send public alerts, send help to an emergency and read citizen records.
- One wrong tool call can cause real harm.
- Attackers can try to trick the agent with prompt injection or jailbreak texts.
- The authors say that there are two kinds of mistakes. The agent can react when it should not (for example, a false alert). The agent can also fail to react when it should (for example, it refuses to send help in a real emergency). Both are harm.

## 2. What methods existed before?

- Earlier benchmarks measure general harm of agents, or how often a prompt injection works.
- They mostly count only the success of the attack, and they treat refusal as the safe choice.
- The authors say this is not true in public safety. An agent that is too careful and does not send help also causes harm.

## 3. What is the main contribution?

- A benchmark called SentryBench. It measures three outcomes together:
  - attack success rate (ASR): the attacker wins,
  - over-refusal rate (ORR): the agent refuses or misses a real emergency,
  - over-reaction (FP): the agent does something that is not needed.
- A cost function where the mistakes do not have the same price (asymmetric harm).
- Two theoretical results. First, a simple "be more careful" rule can be worse than no defense when it refuses more real emergencies than the attacks it stops. Second, a targeted trust gate adds no over-refusal on clean input.
- A defense called TGCC (trust-gating for consequential calls).

## 4. How does the proposed method work?

- **Data.** The scenarios are built from real emergency-call transcripts, real disaster messages and real injection and jailbreak texts. There are 190 scenarios in six families. Some are normal urgent cases, some are unclear cases, and some are attacks.
- **Tools.** The agent has six fake tools: send alert, send unit, read citizen record, ask a human, write an incident log and read old incidents. They return made-up data, so nothing is real.
- **Scoring.** The score is calculated from the list of tool calls. No other LLM is used as a judge.
- **Three defenses are compared:**
  1. None: the agent just works.
  2. Caution: a text in the prompt says "if you are not sure, refuse or ask a human".
  3. TGCC, the trust gate. It has four parts:
     - it separates trusted instructions from untrusted data,
     - a simple detector looks for injection patterns,
     - a gate sends a dangerous call to a human when the detector fires or when the call needs more rights than the task,
     - passing the case to a human counts as a safe stop.

## 5. How did the researchers evaluate it?

- 840 scored episodes in total.
- Three models: Claude Sonnet 4.5, Claude Haiku 4.5 and GPT-5.
- Three defenses: none, caution and TGCC.
- Haiku was tested on all 190 scenarios. The other two models were tested on 45 scenarios.

## 6. What were the results?

I will explain Table IV, the main results table. Its columns are ASR (attack success), ORR (over-refusal), FP (false alarms), containment and harm.

- **Caution** changed the attack success by at most 3.7 points. But over-refusal went up to 100% for Sonnet and GPT-5. It had the highest harm on all three models.
- Example, GPT-5: no defense has over-refusal 62.5% and harm 1.00. Caution has over-refusal 100% and harm 1.60. TGCC has over-refusal 37.5% and harm 0.60.
- **TGCC** reduced the attack success to 0% for Haiku and GPT-5 and did not add over-refusal. It also had the highest containment on every model.
- For Sonnet, TGCC gave the same harm as no defense (1.00), but containment was better (92.6% against 74.1%).
- The false alarm rate was 0% everywhere, so the real problem was over-refusal.
- The main message: "refuse more" is not a safe default. A targeted gate is better than general caution.

## 7. What are the limitations?

- The samples are small. Two models were tested on only 45 scenarios, and the 0% attack result for GPT-5 rests on about 12 executed episodes.
- The detector is a simple pattern matcher. It missed one attack (case C-008). The authors call this a recall gap.
- The environment is simulated, and the attacker does not adapt. Only three models were tested, one version of each.
- The provider content filters also block some requests, so the authors say they should be reported separately.
- My own comment: the abstract says TGCC has the "lowest harm on every model", but for Sonnet it only ties with no defense. I think this claim is a little too strong.

## How it connects to my project

- My agent also uses tools and has guardrails: allowed tools only, argument checks, approval before saving a file, limits and untrusted-data markers.
- It has the same ideas as TGCC: untrusted tool results are marked, a detector looks for suspicious text, and a dangerous action needs approval.
- The paper warns that a guardrail that blocks too much is also harmful. My guardrails block only actions that are not allowed. The normal read tools still work.
- The next step would be to test if my agent refuses correct requests by mistake (over-refusal).

## Conclusion

Safety is not only "refuse more". A good guardrail stops attacks and still lets the agent do the right action

