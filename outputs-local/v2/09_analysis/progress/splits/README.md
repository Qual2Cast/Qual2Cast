# Tuning / checking split of the v3_final targets (Fiona, 2026-11-28)

For the model-improvement group (`v2/09_analysis/PROGRESS.md`, "Tuning half and checking half"): tune prompts on the
tuning half, record ledger rows once on the checking half (`progress.py record --targets checking_half.txt`).

- 67 labelled targets of cohort `v3_final` (311 pairs), split within each industry group of
  `v2/09_analysis/scripts/peer_mix.py` (run `peer_mix/20261128T051409Z/targets.csv`), balanced on pairs and grades.
- `tuning_half.txt`: 34 targets, 156 pairs (53 direct, 38 adjacent, 65 not a peer).
- `checking_half.txt`: 33 targets, 155 pairs (53 direct, 40 adjacent, 62 not a peer).
- `v3_split_targets.csv`: every target with ticker, group, half and its label counts.
- `tuning_pairs.csv` / `checking_pairs.csv`: the labelled pairs of each half (target, comp), usable as
  `agent_loop.py --pairs file --pair-file`.

Baseline on the checking half (`progress.py score --cohort v3_final --targets checking_half.txt`, target means):
selector direct precision / recall 80% / 82%; agent grade 2 94% / 62%; agent grade >= 1 54% / 100%; B3 top 7 50% / 99%.
Do not look at checking-half pairs one by one while tuning.
