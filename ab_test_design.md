# A/B test design (proposed, not run)

## Idea
Show customers in high-delay states a more realistic delivery estimate (for example 3 extra days). Late orders average 2.27 stars against 4.29 for on-time orders, and part of that gap may come from missed expectations.

## Groups
- **Control:** sees the current estimate
- **Treatment:** sees the longer estimate
- Randomise by customer, so each customer sees one version only
- Run in states with the highest late rates (for example MA, CE, BA, RJ)

## Metrics
| Type | Metric |
|---|---|
| Main | Average review score |
| Guardrail | Order completion rate |
| Guardrail | Cancellation rate |

## Sample size
Calculated with `sample_size.py` (significance level 5%, power 80%). Fill in your numbers here after running it.

## Decision rule
Roll out only if the review score rises and order completion does not drop beyond an agreed limit (for example 1 percentage point).

## Risks
- A longer estimate may put some customers off buying
- Reviews arrive weeks after delivery, so the test needs a long run
- Only reviewed orders count, so results may not represent customers who don't leave reviews

## Sample size
Baseline review score 4.16 (standard deviation 1.28). Significance level 5%, power 80%, two-sided test.

| Smallest improvement to detect | Reviewed orders per group | Total |
|---|---|---|
| +0.03 stars | 28,793 | 57,586 |
| +0.05 stars | 10,366 | 20,732 |
| +0.10 stars | 2,592 | 5,184 |

Planned target: +0.05 stars, about 20,700 reviewed orders in total.