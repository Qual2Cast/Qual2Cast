# Rubric v3 agent: v3_batch2_2026-11-29a

Pairs scored: 46 (6 targets), targets in batch2_targets.txt.
Status: {'ok': 46}.

## Derived grade vs v3_final (rows: v3_final, columns: agent)

|   v3_final |   0 |   1 |   2 |
|-----------:|----:|----:|----:|
|          2 |   1 |   4 |  17 |
|          1 |   2 |   7 |   0 |
|          0 |  13 |   1 |   1 |

## Per-question agreement

| question           | vs      |   n |   agent_yes_rate |   ref_yes_rate |   raw_agreement |   kappa |
|:-------------------|:--------|----:|-----------------:|---------------:|----------------:|--------:|
| overall_call       | matthew |  46 |            0.478 |          0.457 |           0.891 |   0.782 |
| overall_call       | barbara |  46 |            0.478 |          0.413 |           0.891 |   0.781 |
| overall_call       | terra   |  46 |            0.478 |          0.565 |           0.87  |   0.741 |
| overall_call       | agreed  |  38 |            0.447 |          0.421 |           0.974 |   0.946 |
| same_product       | matthew |  46 |            0.413 |          0.5   |           0.87  |   0.739 |
| same_product       | barbara |  46 |            0.413 |          0.652 |           0.761 |   0.546 |
| same_product       | terra   |  46 |            0.413 |          0.5   |           0.87  |   0.739 |
| same_product       | agreed  |  39 |            0.462 |          0.59  |           0.872 |   0.747 |
| same_customers     | matthew |  46 |            0.652 |          0.652 |           0.913 |   0.808 |
| same_customers     | barbara |  46 |            0.652 |          0.674 |           0.891 |   0.757 |
| same_customers     | terra   |  46 |            0.652 |          0.739 |           0.87  |   0.695 |
| same_customers     | agreed  |  43 |            0.651 |          0.674 |           0.93  |   0.844 |
| same_revenue_model | matthew |  46 |            0.848 |          0.87  |           0.935 |   0.732 |
| same_revenue_model | barbara |  46 |            0.848 |          0.848 |           0.913 |   0.663 |
| same_revenue_model | terra   |  46 |            0.848 |          0.848 |           0.913 |   0.663 |
| same_revenue_model | agreed  |  43 |            0.837 |          0.884 |           0.953 |   0.807 |
| same_chain_step    | matthew |  46 |            0.761 |          0.826 |           0.935 |   0.802 |
| same_chain_step    | barbara |  46 |            0.761 |          0.891 |           0.87  |   0.559 |
| same_chain_step    | terra   |  46 |            0.761 |          0.783 |           0.891 |   0.692 |
| same_chain_step    | agreed  |  43 |            0.814 |          0.884 |           0.93  |   0.731 |
