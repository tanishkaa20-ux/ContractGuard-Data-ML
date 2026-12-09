# ContractGuard – Pilot Success Rule

Research question:

Do flip tests identify incorrect answers better than ordinary confidence scores and second opinions, for the same amount of human work?

This file fixes the H1 decision rule **before** any flip-test result is computed. It was set on 9 December 2026. Do not change these cutoffs after seeing the pilot numbers. If the design of the test changes, write a new dated entry and say why. Do not edit the old cutoffs.

## Hypothesis

H1: Answers that fail the flip test are more likely to be incorrect than answers that pass the flip test.

A row passes the flip test only when both of these are true:

1. The answer changes after the cited evidence is removed and the document is read again.
2. The answer stays the same after a placebo deletion (an unrelated sentence of similar length is removed).

Everything else is a failed flip. That includes an answer that does not move when the evidence is removed, and an answer that moves on the placebo.

## Numbers fixed on 9 December 2026

Compare two error rates on the development set only. The test set stays locked.

- Error rate among answers that **passed** the flip test.
- Error rate among answers that **failed** the flip test.

An answer is an error when the predicted label does not match the ContractNLI gold label.

**Signal (H1 supported).** All three must hold:

1. The failed-flip error rate is higher than the passed-flip error rate.
2. The gap is at least 15 percentage points.
3. Each group contains at least 30 answers.

**Flat (H1 not supported).** The absolute gap is under 5 percentage points, and both groups contain at least 30 answers.

**Inconclusive.** The gap is from 5 up to, but not including, 15 percentage points, or either group has fewer than 30 answers. Do not call this a signal. Collect more rows or change the test design, and record that choice.

## What this rule does not decide

H2 (whether the flip test beats confidence plus a second opinion on a risk-coverage curve) is a separate comparison. It will be judged only after H1, and only if both methods are scored on the same answers and the share of answers sent to a human is reported.

These cutoffs were chosen as a rough practical bar, not from a power calculation and not from our own model scores. The published Span NLI BERT `metrics.json` file was not used to set them.
