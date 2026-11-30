# Rubric v3 agent: v3_checking_2026-11-29b

Pairs scored: 155 (33 targets), targets in checking_half.txt.
Status: {'ok': 154, 'invalid': 1}.

## Derived grade vs v3_final (rows: v3_final, columns: agent)

|   v3_final |   0 |   1 |   2 |   none |
|-----------:|----:|----:|----:|-------:|
|          2 |   2 |  14 |  37 |      0 |
|          1 |  17 |  23 |   0 |      0 |
|          0 |  59 |   2 |   0 |      1 |

## Per-question agreement

| question           | vs      |   n |   agent_yes_rate |   ref_yes_rate |   raw_agreement |   kappa |
|:-------------------|:--------|----:|-----------------:|---------------:|----------------:|--------:|
| overall_call       | matthew | 154 |            0.357 |          0.37  |           0.922 |   0.832 |
| overall_call       | barbara | 154 |            0.357 |          0.403 |           0.877 |   0.739 |
| overall_call       | terra   | 154 |            0.357 |          0.435 |           0.896 |   0.784 |
| overall_call       | agreed  | 133 |            0.376 |          0.368 |           0.962 |   0.92  |
| same_product       | matthew | 154 |            0.247 |          0.351 |           0.883 |   0.725 |
| same_product       | barbara | 154 |            0.247 |          0.565 |           0.682 |   0.403 |
| same_product       | terra   | 154 |            0.247 |          0.279 |           0.968 |   0.916 |
| same_product       | agreed  | 121 |            0.306 |          0.446 |           0.86  |   0.707 |
| same_customers     | matthew | 154 |            0.494 |          0.571 |           0.87  |   0.741 |
| same_customers     | barbara | 154 |            0.494 |          0.623 |           0.779 |   0.56  |
| same_customers     | terra   | 154 |            0.494 |          0.617 |           0.851 |   0.702 |
| same_customers     | agreed  | 122 |            0.549 |          0.623 |           0.91  |   0.815 |
| same_revenue_model | matthew | 154 |            0.76  |          0.786 |           0.948 |   0.852 |
| same_revenue_model | barbara | 154 |            0.76  |          0.799 |           0.935 |   0.812 |
| same_revenue_model | terra   | 154 |            0.76  |          0.773 |           0.961 |   0.891 |
| same_revenue_model | agreed  | 146 |            0.774 |          0.808 |           0.966 |   0.897 |
| same_chain_step    | matthew | 154 |            0.727 |          0.786 |           0.929 |   0.807 |
| same_chain_step    | barbara | 154 |            0.727 |          0.805 |           0.857 |   0.605 |
| same_chain_step    | terra   | 154 |            0.727 |          0.753 |           0.922 |   0.798 |
| same_chain_step    | agreed  | 133 |            0.797 |          0.842 |           0.955 |   0.848 |
