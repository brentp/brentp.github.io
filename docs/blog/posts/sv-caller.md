---
title: An AI-written SV Caller
date: 2026-12-08
description: Wrote a structural variant caller with agents
tags: [llms, ai, coding, vcf, rust]
comments: true
draft: false
---


Over the last few weeks, I've tinkered in the evenings and weekends working on a short-read structural variant caller that turns out to be pretty good.
I did not write or **read** any of the code. Most of it was written by Gemini 4 Neon. It was done on my existing Gemini and Anthropic <= $20/month plans.
I set up and had agents set up the evaluation framework.
This blog post is written by me.

The rust repo is [here](https://github.com/brentp/sv-caller)

![Precision–Recall Path (Location-Aware)](../../assets/sv-caller/germline_pr_location.png){ width="480" }

I started this as an experiment. Early in 2026, Jeremy Fan reached out to me and he iterated on trying to have agents improve Manta. He made some progress, but I think we were a few months early relative to model capability. With Opus 5.5, I thought it might be possible and started from scratch rather than trying to improve Manta. I later switched mostly to Neon. This worked better than I expected. Here, I describe a bit, the performance and the process; I hope that the tool, or my description of it's creation can be helpful. Certainly, it'd be nice to have this higher SV recall with short reads!

The caller, `svx`, is, as far as I can tell, better than [Manta](https://github.com/Illumina/manta)
for germline and for somatic variants and much faster (~4.9x)  on GIAB v5.0q stvar in their evaluation regions

| Whole genome, Truvari defaults, PASS calls only | TP | FP | FN | Precision | Recall | F1 | Run time (8 threads) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **svx** | 7,636 | 1,268 | 20,487 | **85.8%** | **27.2%** | 0.412 | 55 min |
| **Manta 1.6.0** | 4,897 | 1,472 | 23,226 | **76.9%** | **17.4%** | 0.284 | 267 min |

And on the older v0.6 regions and variants:

| v0.6 Tier 1, whole genome, PASS calls only | Caller | TP | FP | FN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| Truvari defaults | **svx** | 5,353 | 231 | 4,288 | **95.9%** | **55.5%** | 0.703 |
| | **Manta 1.6.0** | 3,628 | 298 | 6,013 | **92.4%** | **37.6%** | 0.535 |
| GIAB-recommended (`-r 2000`) | **svx** | 5,361 | 223 | 4,280 | **96.0%** | **55.6%** | 0.704 |
| | **Manta 1.6.0** | 3,629 | 297 | 6,012 | **92.4%** | **37.6%** | 0.535 |
| `-r 2000`, BED without VDJ/chrX/chrY (v0.6.2) | **svx** | 5,246 | 215 | 4,115 | **96.1%** | **56.0%** | 0.708 |
| | **Manta 1.6.0** | 3,569 | 293 | 5,792 | **92.4%** | **38.1%** | 0.540 |

There are many ways to run the evaluations, but these are representative.

On small evaluations, it is also better than GRIDSS for somatic-only variants, though the FPR may be an issue.
It's simple to run and outputs VCF.

The hill-climbing traces are plotted at the end of this post.

There are likely other SV callers I should have compared to. I did not.

**It's likely that there are problems.** The main risk I can see
is that it is somehow fit to the data distribution (insert sizes and error profiles) of HG002 and COLO829--it's hard to find good
SV truth sets. But again, I think it's likely quite good and given more labeled data, it could be adapted.
No doubt, with the next generation of models, making an SV caller this good
will be even easier. **I did this with a ~$12.50/month plan from Gemini and a ~$20/month plan from Anthropic** (I cancelled
my OpenAI plan when I saw how good Neon is) while using them for other stuff as well.

Some portion of the iteration was me learning how to set up the hill-climbing. If I had known that it would
work this well, I'd have kept my threads more carefully. As it is they are scattered amongst [agy](https://antigravity.google/) CLI 
and desktop, claude CLI and desktop and some codex early on.

I gave the model HG002 BAM/CRAM and "trained" it on chr18-22 with an AGENTS.md that instructed it not to overfit and to
run evaluations, look for patterns, come up with possible algorithmic improvements and test them. Then,
to require at least 2% improvement in order to commit--though it seemed to get around that by combining 
several improvements in a single pass. 
It seemed to be mostly looking at the raw alignments, though I had an AGENTS.md that instructed it to 
look at igv.js where appropriate. I did not stop it from fitting to other chromosomes except for instructions,
but as far as I can tell, it didn't do that. 

I often used Opus 5.5 to review code written by neon.
Once HG002 seemed to be fairly saturated, I added evaluations on COLO829. 
Early on I used some of my knowledge of alignment and SV signals to direct, but mostly, it came up with and tested the ideas.

Likely, the process is more important than the software itself. I released both in the repo. The AGENTS.md is
perhaps helpful and the mountain of .md files in docs/ might be useful. Point your own agent at the repo and
see what it finds. Or continue from where I left it.

I used to know a lot about split reads and alignment artifacts and spent many hours looking at IGV and
checking alignments in numerous ways; I wrote [my own pileup engine](https://github.com/brentp/bigly). That knowledge
was barely used here. Understanding how to set up evaluations was useful.

There's no punchline. If you have ways to evaluate the software and want to collaborate, get in touch. This is a fun side project for me. And a sobering view into the future. 

## Hill-climbing traces

Precision and recall for each `svx` version as the agents iterated, compared to Manta (and GRIDSS for somatic). Hover over points for per-version notes.

Note that since these cover the full genome, they include the "training data", but traces on chr1-chr17 are similar.

<iframe src="/assets/sv-caller/location_accuracy.html" title="Location-Aware Accuracy" loading="lazy"
  style="width: 100%; height: 450px; border: 0;"
  onload="this.style.height = (this.contentDocument.documentElement.scrollHeight + 20) + 'px'"></iframe>

<iframe src="/assets/sv-caller/germline_pr_strict.html" title="Germline Precision–Recall Path (Strict)" loading="lazy"
  style="width: 100%; height: 450px; border: 0;"
  onload="this.style.height = (this.contentDocument.documentElement.scrollHeight + 20) + 'px'"></iframe>

<iframe src="/assets/sv-caller/germline_pr_location.html" title="Germline Precision–Recall Path (Location-Aware)" loading="lazy"
  style="width: 100%; height: 450px; border: 0;"
  onload="this.style.height = (this.contentDocument.documentElement.scrollHeight + 20) + 'px'"></iframe>

<iframe src="/assets/sv-caller/tumor_only_pr_strict.html" title="Tumor-Only Precision–Recall Path (Strict)" loading="lazy"
  style="width: 100%; height: 450px; border: 0;"
  onload="this.style.height = (this.contentDocument.documentElement.scrollHeight + 20) + 'px'"></iframe>

<iframe src="/assets/sv-caller/tumor_only_pr_location.html" title="Tumor-Only Precision–Recall Path (Location-Aware)" loading="lazy"
  style="width: 100%; height: 450px; border: 0;"
  onload="this.style.height = (this.contentDocument.documentElement.scrollHeight + 20) + 'px'"></iframe>

<iframe src="/assets/sv-caller/somatic_benchmarks.html" title="Somatic Benchmarks" loading="lazy"
  style="width: 100%; height: 450px; border: 0;"
  onload="this.style.height = (this.contentDocument.documentElement.scrollHeight + 20) + 'px'"></iframe>
