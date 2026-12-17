# Ada Style Quiz — Merry Shipmas Submission

## Project name
Ada Style Quiz

## Tagline
Discover your style through 15 deterministic questions and get practical outfit formulas.

## Description
Ada is an English-language styling agent that asks 15 questions across color,
silhouette, fabric, occasion and expression preferences. Deterministic scoring
reveals your primary and secondary style, then provides three outfit formulas,
styling pitfalls and one secondary-style suggestion. It is a preference-based
styling exercise, not a scientific personality test.

Each answer maps to one of four style types: Cool, Relaxed, Vivid or Neat.
Ada uses fixed questions, option mappings, point values and a documented tie
order. There is no language-model guessing, paid inference API or external
fashion database in the scoring path. The same answers always produce the
same result.

## Links
- ASI:One agent: https://asi1.ai/ai/agent1qttuunr9d77tjx7l3ugzxugz9e7cz55669tc76sq9pqfmpxv4fzvs8c776r
- Agentverse profile: https://agentverse.ai/agents/details/agent1qttuunr9d77tjx7l3ugzxugz9e7cz55669tc76sq9pqfmpxv4fzvs8c776r/profile
- Agent address: `agent1qttuunr9d77tjx7l3ugzxugz9e7cz55669tc76sq9pqfmpxv4fzvs8c776r`
- Demo video: `demo/ada-demo.mp4` (in this package)
- Source: public GitHub repository (link to be added on push)

## How to try it
Open the ASI:One link above (or Agentverse profile → Chat with Agent), send
`Start`, then reply `A`, `B` or `C` to each of the 15 questions. Commands:
`help`, `restart`, `report`.

## Technical highlights
- Real uAgents agent speaking the Agent Chat Protocol, registered on
  Agentverse (Active, ASI Available) and reachable inside ASI:One chat.
- Deterministic scoring engine with zero runtime dependencies
  (`ada_agent/engine.py`): fixed question bank, option→style mapping, point
  values and tie order (Cool, Relaxed, Vivid, Neat). Fully reproducible —
  same answers, same report, every time.
- Session state machine isolated by sender + protocol session ID, with
  message-ID deduplication so redelivery never consumes an answer twice.
- No LLM inference, paid API or external database in the scoring path:
  fast, free to run, and explainable (score totals are shown in the report).
- Engine covered by unit tests (`tests/test_engine.py`) and a built-in
  self-test (`python -m ada_agent.engine --self-test`).

## Feedback & iteration log
- 2026-12-17 — Live ASI:One test found a real bug: ASI:One prefixes answers
  with an `@agent1...` mention, so a reply like `@agent1... A` was rejected
  with "Please choose one option for the current question." Fixed by
  stripping mention tokens before matching commands/choices
  (`clean_text()` in `ada_agent/agent.py`), redeployed, and re-verified with
  a full 15-question live run in ASI:One ending in a complete style report
  (Primary: Cool, Secondary: Relaxed).
- Known issue: ASI:One search does not yet surface "Ada Style Quiz" by name;
  the direct ASI:One / Agentverse links above work. Discovery tags are being
  added to improve search visibility.
