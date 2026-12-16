<p>
  <a href="https://thinksmart.systems">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/thinksmart-systems/.github/main/brand/wordmark-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/thinksmart-systems/.github/main/brand/wordmark-light.svg">
      <img alt="ThinkSmart Systems" src="https://raw.githubusercontent.com/thinksmart-systems/.github/main/brand/wordmark-light.svg" height="44">
    </picture>
  </a>
</p>

We’re building [Alan](https://alanworks.app), a programmable environment for running agents on your own machine. We also use it in a book reader, an investment research app and a CAD system.

- **[Slowpage](https://slowpage.app)** · [Repository](https://github.com/thinksmart-systems/slowpage)<br>
  Ask a question in the margin of an EPUB or PDF. The [reader](https://github.com/thinksmart-systems/slowpage/blob/main/apps/macos/src/alan/runtime.rs) gives Alan a reference to the note and the current page. The reply goes back to that thread.
- **[M3](https://m3.thinksmart.systems)** · [Repository](https://github.com/thinksmart-systems/m3)<br>
  M3 calculates financial figures from filings in Rust. Alan can challenge your interpretation. You can [keep the disagreement](https://github.com/thinksmart-systems/m3/blob/main/crates/m3-core/src/alan_disagreement.rs) and check it against a later filing. M3 is for research and simulation only.
- **[Cadio](https://usecad.io)** · [Repository](https://github.com/thinksmart-systems/cadio)<br>
  Model a part visually or in Rust. An agent can read the [current document revision](https://github.com/thinksmart-systems/cadio/blob/main/crates/cadio-app/src/agent/ap_fs.rs) and submit a plan with [`if_revision`](https://github.com/thinksmart-systems/cadio/blob/main/crates/cadio-app/src/session/plan.rs). If you’ve edited the part in the meantime, Cadio can reject the stale plan.

In [Alan](https://github.com/thinksmart-systems/alan), agents run as ordinary processes. Each app starts its own Alan Host and exposes part of its state as files under `/mnt`. The [app SDK](https://github.com/thinksmart-systems/alan/tree/main/crates/app-sdk) handles both sides of that connection.

[Why we build these tools](https://github.com/thinksmart-systems/.github/blob/main/docs/manifesto.md) · [Product principles](https://github.com/thinksmart-systems/.github/blob/main/docs/product-principles.md) · [Architecture](https://github.com/thinksmart-systems/.github/blob/main/docs/ecosystem-architecture.md) · [Progress](https://github.com/thinksmart-systems/.github/tree/main/docs/progress)
