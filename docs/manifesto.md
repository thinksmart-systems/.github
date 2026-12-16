# Why we build these tools

The hole in [Cadio’s motor plate](https://github.com/thinksmart-systems/cadio/blob/a7f0189cb41f3e520d6544cfa6694c1f02df6255/website/film/src/lib.rs) is 22.4 mm across. An agent editing the design could write `let bore = 22.4;`. Here’s what the example actually does.

```rust
let bore = pilot + 2.0 * clearance;
```

For a 22 mm pilot and 0.20 mm of radial clearance, both versions produce exactly the same part. Switch to a 30 mm pilot and one of them still gives you a 22.4 mm hole.

I can hand the second design to someone who’s never seen the conversation. They can change the pilot diameter, run the [fit tests](https://github.com/thinksmart-systems/cadio/blob/a7f0189cb41f3e520d6544cfa6694c1f02df6255/website/film/tests/fit.rs), and get on with building the thing. They don’t need a model to size the hole again.

I’d like Cadio to be a programmable geometry system where agents can build the modeling tools themselves. For this particular job, a Rust function and a few tests will do.

## A question in the margin

Suppose I’m reading an annual report in Slowpage. Membership fee revenue went up. I write in the margin, “Did the renewal rate go up?”

A year later, I want that note to take me back to the paragraph I was reading. Often the useful bit is in the sentence just before the one I highlighted. It’s hard to build up much knowledge of a business over the years if all I keep is a collection of quotes.

Now suppose I wrote in M3 that the increase was evidence of customer loyalty. Alan points out that the company opened new stores. Could new members account for all of the increase? I want to keep my original reasoning next to that objection, especially if I turn out to be wrong.

In Slowpage I can find out what the company said. In M3 I can find out how I managed to read more into it than it said.

## Where Alan fits

We’re building Alan as a programmable personal computing environment. Each app keeps its own data locally and controls what Alan can see. For the motor plate, the best outcome is a piece of code that runs without Alan. In M3, I’d like to ask Alan once to check the next filing for a comparable renewal rate.

That’s a small example of what we mean by [proactive](https://github.com/thinksmart-systems/alan/blob/main/docs/adr/0070-proactive-personal-computing.md). By the time I open M3, the new disclosure should be next to my original judgment. If the company still only reports total fees, I still don’t know the renewal rate. M3 can check the arithmetic. I have to decide what to make of it.

We haven’t built that handoff. I’d try it with two filings and one note on my machine, with access limited to those three items. I’m still unsure how much integration Slowpage and M3 need. Would a link back to the passage do?

[Product principles](product-principles.md) · [Architecture](ecosystem-architecture.md) · [Progress](progress/)
