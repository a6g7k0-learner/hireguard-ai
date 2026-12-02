# HireGuard AI — Submission and Testing Note

## Problem
Post-offer candidates in long notice periods may disengage or accept competing offers. Recruiters need a clear view of engagement signals and timely, empathetic follow-up suggestions.

## Approach
The prototype combines synthetic interaction logs with transparent heuristic rules for response latency, missed meetings, sentiment phrases, compensation questions, competing-offer mentions and time since last touchpoint. It maps the score to Low (0–29), Medium (30–59) and High (60–100).

## Counter-offer scenario
An illustrative estimate combines notice days remaining, role-demand category and competing-offer signal. It is a scenario heuristic, not a trained or validated probability.

## Safe failure
No or invalid interaction history returns “Insufficient data”. Uploaded candidate files are checked for required columns and duplicate candidate IDs. Suggested emails are drafts only; the app does not send messages or make hiring decisions.

## Tests
Run `pytest -q`. The included tests cover empty logs, competing-offer detection, negation handling and personalized email drafts.
