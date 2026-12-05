# Research Paper Selection - Semester Week 14 (A level)

## Title

SentryBench: A Cost-Sensitive Benchmark for Adversarial Robustness of Tool-Using LLM Agents in Public-Safety Deployments

## Authors

Md Abu Yusuf, Oyshi Tabassum Aditi, Md Faysal Hosain Mazed

## Original Public Release Date

25 October 2026 (arXiv version 1).

## Paper Link

https://arxiv.org/abs/2610.34535

## Relevance and Technical Contribution

The paper is about LLM agents that use tools which can cause real harm (for example sending public alerts or using citizen records). It is relevant to my project because my agent also uses tools and has guardrails against prompt injection and unsafe actions.

The authors say that older benchmarks look at general harm or at the success of prompt injection, and they assume that refusing is always safe. In their setting, an agent that refuses too much can also cause harm. They introduce a benchmark called SentryBench that measures three things together: attack success, over-refusal and over-reaction. They also give a cost function and two theoretical results, and they test defenses in 840 scored episodes with three models. A "trust-gating" wrapper gave the lowest harm for every model.

I find it interesting because it shows that safety is not only "refuse more". A good guardrail must stop attacks without blocking real, correct actions.

## Figure, Algorithm, or Experiment to Explain

I will explain the trust-gating defense (the method) and Table IV, the main results table. Table IV compares three defenses (none, "refuse more" caution and trust-gating) on three models. For example, "refuse more" caution made over-refusal 100% for two models and gave the highest harm, but trust-gating kept attacks and over-refusal low.
