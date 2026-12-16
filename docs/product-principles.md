# Product principles

[Manifesto](manifesto.md) · [Architecture](ecosystem-architecture.md) · [Progress](progress/)

## Protect the work and the person doing it

1. **Keep the source close.** A note returns to its passage, a financial figure to the filing and formula, a measurement to a feature and revision. Show a gap when the source cannot be recovered.
2. **Separate evidence, inference, and choice.** Domain code computes. Agents can find counterexamples. Preserve disagreement, authorship, and the evidence available at the time. Only the person can sign their judgment.
3. **Keep control local.** Make durable work inspectable. Explain what a handoff or remote model call would disclose. Let the owner limit, pause, or withdraw access.
4. **Respect attention.** Complete authorized, verifiable preparation quietly. Keep an inspectable record. Group duplicates. Show an unresolved decision at the passage, review item, feature, or project where the person can act. Incomplete coverage must remain visible.
5. **Let methods outlive a session.** Give a reusable tool explicit inputs, limits, tests, and a way to remove it. Keeping a result, installing a tool, and scheduling it are separate choices.

## Design exercise · a motor plate

Our direction for Cadio is **a programmable geometry system where agents can build the modeling tools themselves.**

A 22 mm pilot will not fit a 21 mm bore. A radial clearance of 0.20 mm calls for a 22.4 mm bore. The [existing example](https://github.com/thinksmart-systems/cadio/tree/a7f0189cb41f3e520d6544cfa6694c1f02df6255/website/film) checks three pilot sizes and compares the volume against a separate calculation.

The next experiment is to have an agent turn that rule into a tool. Give another designer a different plate and an unseen size. Can they reuse it without explaining the formula again? Test a refused input and confirm the stored work is reviewable without the authoring extension. A future delegated check could flag only variants whose fit failed or could not be verified. The authoring agent cannot relax the tolerance.

## Design exercise · a question across two filings

A reader asks in Slowpage whether rising membership fees prove that more members renewed. With explicit consent, pass one excerpt, its location and revision, and the question to M3. Treat it as unverified until matched to the disclosure. Alan could point out that new stores also explain growth. The person chooses what to check next.

On the next filing, compare like-for-like renewals. If only total fees are available, renewals remain unknown. Repeated input should not create a second interruption. A revision should preserve the first report. The reader should be able to get back to the exact passage.

This is a proposed experiment based on [M3's fictional case](https://github.com/thinksmart-systems/m3/blob/main/docs/design-principles.md). Try a manual, scoped handoff first. Keep the single-app path if it is easier.
