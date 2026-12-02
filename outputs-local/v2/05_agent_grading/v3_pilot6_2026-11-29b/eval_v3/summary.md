# Rubric v3 agent: v3_pilot6_2026-11-29b

Pairs scored: 36 (6 targets), targets in pilot_targets.txt.
Status: {'ok': 36}.

## Derived grade vs v3_final (rows: v3_final, columns: agent)

|   v3_final |   0 |   1 |   2 |
|-----------:|----:|----:|----:|
|          2 |   0 |   5 |   7 |
|          1 |   6 |   4 |   0 |
|          0 |  12 |   2 |   0 |

## Per-question agreement

| question           | vs      |   n |   agent_yes_rate |   ref_yes_rate |   raw_agreement |   kappa |
|:-------------------|:--------|----:|-----------------:|---------------:|----------------:|--------:|
| overall_call       | matthew |  36 |            0.361 |          0.333 |           0.917 |   0.816 |
| overall_call       | barbara |  36 |            0.361 |          0.361 |           0.944 |   0.88  |
| overall_call       | terra   |  36 |            0.361 |          0.472 |           0.778 |   0.549 |
| overall_call       | agreed  |  33 |            0.364 |          0.333 |           0.97  |   0.933 |
| same_product       | matthew |  36 |            0.222 |          0.361 |           0.861 |   0.672 |
| same_product       | barbara |  36 |            0.222 |          0.639 |           0.583 |   0.278 |
| same_product       | terra   |  36 |            0.222 |          0.333 |           0.833 |   0.591 |
| same_product       | agreed  |  24 |            0.333 |          0.5   |           0.833 |   0.667 |
| same_customers     | matthew |  36 |            0.5   |          0.556 |           0.833 |   0.667 |
| same_customers     | barbara |  36 |            0.5   |          0.694 |           0.639 |   0.278 |
| same_customers     | terra   |  36 |            0.5   |          0.694 |           0.75  |   0.5   |
| same_customers     | agreed  |  21 |            0.714 |          0.714 |           0.905 |   0.767 |
| same_revenue_model | matthew |  36 |            0.694 |          0.75  |           0.944 |   0.862 |
| same_revenue_model | barbara |  36 |            0.694 |          0.75  |           0.944 |   0.862 |
| same_revenue_model | terra   |  36 |            0.694 |          0.722 |           0.972 |   0.933 |
| same_revenue_model | agreed  |  36 |            0.694 |          0.75  |           0.944 |   0.862 |
| same_chain_step    | matthew |  36 |            0.75  |          0.889 |           0.861 |   0.545 |
| same_chain_step    | barbara |  36 |            0.75  |          0.917 |           0.833 |   0.429 |
| same_chain_step    | terra   |  36 |            0.75  |          0.778 |           0.861 |   0.615 |
| same_chain_step    | agreed  |  35 |            0.771 |          0.914 |           0.857 |   0.481 |
