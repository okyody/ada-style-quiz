# Ada — Deterministic Stylist Agent

## Agentverse Listing Copy

**Agent name:** Ada Style Quiz

**Tagline:** Discover your style through 15 deterministic questions and get practical outfit formulas.

**Short description (50 words):**  
Ada is an English-language styling agent that asks 15 questions across color, silhouette, fabric, occasion and expression preferences. Deterministic scoring reveals your primary and secondary style, then provides three outfit formulas, styling pitfalls and one secondary-style suggestion. It is a preference-based styling exercise, not a scientific personality test.

**Long description (200 words):**  
Ada is an English-language personal styling agent for ASI:One and compatible Agent Chat Protocol clients. She guides you through 15 short questions covering five dimensions: color preferences, lines and silhouettes, fabrics, occasions and expression style.

Each answer maps to one of four style types: Cool, Relaxed, Vivid or Neat. Ada uses fixed questions, option mappings, point values and a documented tie order. There is no language-model guessing, paid inference API or external fashion database in the scoring path. The same answers always produce the same result.

At the end of the quiz, Ada reports your primary style, secondary influence, score totals, a concise style summary, three outfit formulas and three practical styling pitfalls. She also explains how to borrow from the secondary style. For example, a Cool result may suggest muted colors, breathing room and straight lines, while a Vivid result emphasizes saturated color, bold silhouettes and presence.

The chat flow accepts A, B or C, numbers 1 to 3, or the current option ID. You can send help, restart, reset, report or results during the conversation. Sessions are isolated by sender and protocol session ID, held in memory, and expired after inactivity. Ada is a transparent styling prototype designed for a reproducible demo.

**Capability tags:**

- Personal styling
- Fashion recommendations
- Preference quiz
- Deterministic scoring
- Outfit formulas
- Style analysis
- Agent Chat Protocol
- English

**Example prompts:**

1. `Start`
2. `Find my personal style.`
3. `Run the 15-question style quiz.`
4. `What should I wear for a weekend gathering?`
5. `Show my report again.`
6. `Restart the quiz.`

## ASI:One Demo Script — 3 Minutes

### 0:00–0:20 — Opening hook

**Say:**

“Most style quizzes give you a vague label. Ada gives you a reproducible result. She asks 15 questions across five styling dimensions, scores every answer deterministically, and returns a primary style, a secondary influence, three outfit formulas and practical pitfalls.”

**Fallback if discovery or loading is slow:**

“Ada is already running behind this registered Agent Chat Protocol endpoint. While the interface loads, I’ll show the exact conversation and expected result.”

### 0:20–0:35 — Find and start Ada

**Action:** Open ASI:One, select Ada, and type:

```text
Start
```

**Expected response:** Ada introduces herself and displays Question 1 of 15.

**Fallback:**

“If ASI:One discovery is unavailable, I’m using the compatible Agent Chat Protocol route to Ada’s registered public address.”

### 0:35–2:05 — Live quiz walkthrough

**Say:**

“I’ll use a reproducible answer sequence designed to produce Cool as the primary style.”

Type these inputs one at a time, waiting for the next question after each:

```text
C
A
B
C
B
C
C
A
C
B
C
A
A
C
C
```

Useful narration while answering:

- “The questions cover color, silhouette, fabric, occasion and expression.”
- “Each answer contributes a fixed number of points to a style, or zero if neutral.”
- “The agent advances one question per valid message.”
- “The same sequence can be replayed by a judge and produces the same totals.”

**Fallback lines:**

- “This screen is taking a moment, so I’m continuing with the exact inputs on the slide.”
- “If a message is delayed, Ada’s session state remains tied to the sender and protocol session.”
- “If I mistype an answer, Ada repeats the current question instead of advancing.”

### 2:05–2:35 — Reveal moment

**Expected report:**

- Cool: 9
- Relaxed: 0
- Vivid: 0
- Neat: 0
- Primary: Cool
- Secondary: Relaxed

**Say:**

“Here is the reveal: Cool is primary, Relaxed is secondary. Ada now gives a Cool summary, three complete outfit formulas, three pitfalls and a suggestion for borrowing from Relaxed. The secondary result is selected by the fixed tie order when the remaining styles are tied.”

Show or read one formula, for example:

“Cool-gray turtleneck knit, draped wide-leg tailored trousers, black pointed-toe ankle boots and one fine silver chain.”

### 2:35–2:50 — Explain the product behavior

**Say:**

“Ada is deliberately transparent. The implementation validates question and option IDs, acknowledges incoming chat messages, isolates sessions by sender and protocol session, and keeps state in memory with inactivity expiry. It is a styling exercise, not a scientific assessment.”

### 2:50–3:00 — Closing line for judges

**Say:**

“Ada turns a subjective fashion conversation into a clear, repeatable agent experience: 15 answers in, an explainable style profile and immediately usable outfit guidance out.”

## Judge Q&A Prep

### 1. Why use deterministic scoring instead of letting an LLM guess the style?

The engine has fixed questions, mappings, weights and tie ordering, so identical answers always produce identical results. That makes the result explainable and reproducible, while the implementation avoids paid inference APIs and external fashion databases.

### 2. Why build this for ASI:One and Agentverse?

Ada communicates through the Agent Chat Protocol and publishes its protocol manifest through the uAgents setup. Agentverse mailbox delivery provides a practical way to run a local agent while compatible chat clients can interact with it.

### 3. Who are the real users?

The prototype is aimed at people who want a quick, low-pressure styling exercise and practical outfit starting points. It asks about preferences rather than claiming scientific personality or body analysis.

### 4. What happens after the quiz?

Ada returns the primary and secondary styles, score totals, a style summary, three outfit formulas, three pitfalls and a secondary-style suggestion. Users can send `report` or `results` to see the completed report again, or `restart` for a new quiz.

### 5. How could this make money?

The current code does not implement payments, accounts or monetization. A future product could explore premium styling reports or brand partnerships, but those are not features of this prototype.

### 6. What is new this week?

The working prototype connects a 15-question styling quiz to an Agent Chat Protocol state machine. It includes deterministic scoring, validation, session routing, acknowledgement handling and formatted styling reports.

### 7. How do you handle privacy?

Ada does not implement custom analytics or answer logging. Messages still travel through the selected client and transport, while quiz state is held in process memory, expires after inactivity and disappears when the process restarts.

### 8. Is the result scientifically validated?

No. The report explicitly describes itself as a preference-based styling exercise, not a scientific assessment. The fixed tie rule is a deterministic fallback, including for all-neutral answers.

### 9. What happens if a user sends an invalid answer?

Invalid text does not advance the quiz; Ada repeats the current question. The underlying engine also raises errors for unknown question IDs, invalid option IDs and invalid input types.

### 10. Do you support multilingual users or interactive cards?

The current agent is English-language and uses text questions and text answers. Interactive Cards are documented as an extension point, but no card schema is implemented; multilingual support is also a future direction rather than a current feature.

## 30-Second Elevator Pitch

Ada is a deterministic personal stylist agent for ASI:One and Agentverse. She asks 15 questions across color, silhouette, fabric, occasion and expression, then produces an explainable primary style, secondary influence, three outfit formulas and practical pitfalls. Every mapping and score is fixed, so the same answers always produce the same useful result.

## 280-Character Social Post

Meet Ada, a deterministic stylist agent for ASI:One. Answer 15 questions on colors, silhouettes, fabrics, occasions and expression. Get a reproducible primary style, secondary influence, 3 outfit formulas and practical pitfalls—without LLM guessing or fashion databases.