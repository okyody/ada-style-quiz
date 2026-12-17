# Ada — Your Deterministic Stylist Agent

Ada is an English-language stylist prototype for the Merry Shipmas hackathon,
Fetch.ai track. Through the Agent Chat Protocol, she asks 15 questions and returns
a primary style, a secondary influence, three outfit formulas and three styling
pitfalls.

The quiz explores five dimensions:

- Color preferences
- Lines and silhouettes
- Fabrics
- Occasions
- Expression style

The four styles are Cool, Relaxed, Vivid and Neat. All questions, option mappings,
weights and tie ordering are translated from the supplied Chinese styling quiz.
No language model, paid inference API or external fashion database is needed.

This is a preference-based styling exercise, not a scientific personality test.

## Architecture

    User in ASI:One or another compatible chat client
                         |
                  Agent Chat Protocol
                         |
             Agentverse mailbox / direct endpoint
                         |
                 ada_agent/agent.py
             acknowledgement + session routing
                         |
             one-question-at-a-time state machine
                         |
                 ada_agent/engine.py
          fixed question bank + deterministic scores
                         |
       primary + secondary + formulas + pitfalls
                         |
                 TextContent response

Interactive Cards are a documented extension point in agent.py. The prototype
currently sends text questions and accepts text answers.

## Files

    ada_agent/
        engine.py
        agent.py
    tests/
        test_engine.py
    requirements.txt
    README.md

Run commands from the repository root. Python supports ada_agent as a namespace
package, so an __init__.py file is not required for these module commands.

## Local setup

Use Python 3.10 or newer.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt

On Windows, activate with:

    .venv\Scripts\activate

The dependency ranges are starting constraints, not an assertion that every
allowed release has been tested. Before deploying, verify the resolved SDK
versions against the official Chat Protocol example and keep an exact lock:

    python -m pip freeze > requirements.lock.txt

SDK reference points:

- uAgents documentation: https://uagents.fetch.ai/docs
- Official Chat Protocol example:
  https://github.com/fetchai/uAgents/blob/main/python/examples/03-protocols/12-chat_protocol.py
- Official uAgents source: https://github.com/fetchai/uAgents

This generated prototype has not been executed or validated against live
Agentverse services.

## Run the engine without agent dependencies

The engine itself uses only the Python standard library.

Interactive terminal quiz:

    python -m ada_agent.engine

Built-in smoke checks:

    python -m ada_agent.engine --self-test

Score a JSON answer mapping:

    python -m ada_agent.engine --answers '{"q1":"q1a","q2":"q2b"}'

Python API:

    from ada_agent.engine import score_answers, build_report

    result = score_answers({"q1": "q1a", "q2": "q2b"})
    assert result["main"] == "cool"
    assert result["sub"] == "vivid"

    report = build_report({"q1": "q1a"})

score_answers returns:

    {
        "scores": {"cool": 2, "relaxed": 0, "vivid": 2, "neat": 0},
        "main": "cool",
        "sub": "vivid"
    }

Each question has one strong option worth 2 points, one weak option worth
1 point and one neutral option worth 0 points. Points accumulate directly
across all questions; dimensions are not separately normalized.

Ranking uses descending total, then the fixed order:

    cool > relaxed > vivid > neat

Primary and secondary are always distinct. Even all-neutral answers return
Cool / Relaxed because of that tie rule; this is a deterministic fallback,
not evidence of a strong preference.

Partial mappings are accepted, matching the original scoring behavior.
The chat flow requests all 15 answers before producing a report. Unknown
question IDs, invalid option IDs and invalid input types raise ValueError.
This explicit validation is stricter than the original frontend, which
silently ignored invalid answers.

## Tests

    python -m pytest -q

Tests cover all four primary styles with explicit complete answer fixtures,
exact totals, secondary selection, positive and zero-score ties, neutral
answers, partial input and malformed input.

## Run the chat agent

Generate a private seed:

    python -c "import secrets; print(secrets.token_hex(32))"

Set it in your environment, then start Ada:

    export ADA_AGENT_SEED='replace-with-your-generated-private-seed'
    export ADA_AGENT_NAME='ada-stylist'
    export ADA_MAILBOX_ENABLED='true'
    export ADA_AGENTVERSE='agentverse.ai'
    python -m ada_agent.agent

Keep the seed private and stable: changing it changes the agent identity.
The agent prints its public address at startup.

Configuration:

| Variable | Default | Purpose |
| --- | --- | --- |
| ADA_AGENT_SEED | Required | Private identity seed |
| ADA_AGENT_NAME | ada-stylist | Local agent name |
| ADA_MAILBOX_ENABLED | true | Enable mailbox delivery |
| ADA_AGENTVERSE | agentverse.ai | SDK Agentverse configuration |
| ADA_PORT | 8000 | Local agent port |
| ADA_ENDPOINT | Unset | Optional publicly reachable submission endpoint |
| ADA_SESSION_TTL_SECONDS | 3600 | Inactivity lifetime of session state |
| ADA_MAX_SESSIONS | 1000 | Maximum concurrent stored sessions |

For direct delivery, provide a reachable HTTPS submission endpoint:

    export ADA_MAILBOX_ENABLED='false'
    export ADA_ENDPOINT='https://your-host.example/submit'
    python -m ada_agent.agent

Configure your reverse proxy to forward that endpoint to Ada's local port.
Mailbox mode avoids requiring your own public inbound endpoint, but the local
process must remain running to handle conversations.

Agentverse account or mailbox credentials, if required by the selected SDK and
connection flow, belong in that platform's supported configuration. This
prototype does not invent an API-key environment variable or automate account
registration.

## Register and connect in Agentverse

1. Sign in at https://agentverse.ai.
2. Start Ada locally with a stable seed and mailbox mode enabled.
3. Use Agentverse's local-agent/mailbox connection flow. Follow any connection
   link or verification instructions produced by the installed SDK and confirm
   that the registered public address matches Ada's startup address.
4. Verify that the mailbox connection is active and keep Ada running.
5. Complete the agent's public profile and discovery settings where available:
   name, description and styling-related capabilities.
6. Confirm that the published manifest advertises the Agent Chat Protocol.
   The code includes it with publish_manifest=True.
7. Send a test message from a compatible chat client and complete the quiz.

Suggested profile description:

> Ada is a deterministic personal styling assistant. Answer 15 short questions
> about colors, silhouettes, fabrics, occasions and expression. Receive your
> primary and secondary style, three outfit formulas and practical styling tips.
> Ask Ada to start a style quiz.

Agentverse interface labels and discovery requirements can change. Follow the
current platform flow if it differs from these general steps. Publishing a
protocol manifest does not guarantee a public listing or automatic discovery.

## ASI:One discovery and demo

After Agentverse connection and discovery setup:

1. Open https://asi1.ai and use its available agent discovery or selection flow.
2. Find Ada by its registered profile or public address, where supported.
3. If natural-language discovery is available, try:
   "Find Ada, the stylist agent that runs a 15-question outfit quiz."
4. Select the actual registered agent and send "Start".
5. Answer A, B or C once per question.
6. After question 15, show the primary/secondary styles, score totals, three
   outfit formulas, pitfalls and secondary-style suggestion.
7. Send "report" to repeat the result or "restart" to begin again.

Search visibility and selection depend on platform availability, account access
and indexing. Validate discovery before the presentation. If discovery is not
available, demonstrate through a compatible Agent Chat Protocol client using
Ada's public address, and describe that route accurately.

For a reproducible Cool demo, answer:

    C A B C B C C A C B C A A C C

Expected totals:

    Cool: 9
    Relaxed: 0
    Vivid: 0
    Neat: 0

Expected primary: Cool. Expected secondary: Relaxed, selected by the tie rule
among the remaining zero-score styles.

For an all-neutral demonstration, answer:

    C A C C C C C C C C C C C C C

All scores are zero; the deterministic result is Cool / Relaxed.

## Conversation behavior

- An opening message introduces Ada and presents question 1.
- Each subsequent valid answer advances exactly one question.
- Accepted answers are A/B/C, 1/2/3 or the current question's full option ID.
- Invalid answers repeat the current question.
- help explains the available commands.
- start, /start, restart and reset begin a fresh quiz.
- report or results repeats a completed report.
- Every received ChatMessage is acknowledged with its message ID.
- Received acknowledgements never advance the quiz.

State is isolated by sender and protocol session ID. It is held in memory and
expires after inactivity; restarting the process loses progress. Duplicate
message IDs are ignored during the stored session. This single-process
prototype does not implement durable delivery, distributed state or an
exactly-once response guarantee.

No custom analytics or answer logging is implemented. Chat messages still
travel through the chosen client and transport.

## Interactive Cards extension

The implementation deliberately leaves Interactive Cards as a commented
integration point. To add them:

1. Verify the current supported card schema and client renderer.
2. Render three buttons carrying the exact engine option IDs.
3. Bind each event to its sender, conversation and current question.
4. Reject stale or mismatched selections.
5. Route validated selections through the same deterministic scoring path.
6. Keep the text presentation for clients without card support.

The existing prototype is fully usable as a text conversation without cards.
