# The 40-criterion questionnaire

`criteria-40.json` is the instrument. Every role is scored 0 to 10 on each of 40 criteria in eight groups: role match (A), industry match (B), requirements match (C), leadership shape (D), outcomes demanded (E), location and logistics (F), market demand (G), win probability (H).

How a score is earned: a 9 or 10 is valid only when the scorer cites a fact id from `packs/facts/james-facts.json`, a quote from the posting, or a research record. Without evidence the score is capped at 8. When the source cannot answer a criterion it is marked N/A and dropped from the mean; a role needs 30 or more scored criteria.

Two composites: fit (A, B, C, D, E, H1, H3, H5) ranks roles; actionability (F, G, H2) tells the outreach strategy and never vetoes a role. Tiers: A means fit 9.0 or more with no fit criterion below 7 and 12 or more criteria at 9 or 10; B means fit 8.0 or more with no fit criterion below 6; C is everything else and only fills a shortfall, flagged.

For every criterion below 9 the scorer writes the figure or fact that would raise it to 9 (`gap_to_9`). That is the list James works from: confirm the fact, or accept the gap.

Some criteria are rules (C1, C2, F2, G1, G3, H1, H2, H5) and compute from the posting date, the must-have count and the people file. The rest are judged by the model at temperature 0 with an evidence quote required.
