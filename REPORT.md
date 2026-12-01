# TaskForge report

- Target: `https://github.com/pallets/click.git` @ `8.1.8` (`934813e4d421071a1b3db3973c02fe2721359a6e`)
- Tasks generated: **10**
- Tasks validated (baseline passes, bug fails, fix passes): **10/10**

## Variation

**Bug type**: boolean_operator_swap x3, comparison_flip x3, off_by_one x3, return_bool_flip x1

**Source file**: src/click/core.py x2, src/click/formatting.py x2, src/click/parser.py x1, src/click/shell_completion.py x2, src/click/types.py x2, src/click/utils.py x1

**Difficulty**: easy x4, hard x3, medium x3

## Tasks

| Task | Difficulty | Bug type | Location | Failing tests | Valid |
|---|---|---|---|---|---|
| click-comparison-flip-f96f8e | easy | comparison_flip | src/click/parser.py:284 | 14 | yes |
| click-off-by-one-e6d455 | hard | off_by_one | src/click/formatting.py:242 | 1 | yes |
| click-comparison-flip-56e856 | easy | comparison_flip | src/click/shell_completion.py:39 | 10 | yes |
| click-comparison-flip-1487a2 | easy | comparison_flip | src/click/core.py:2963 | 12 | yes |
| click-boolean-operator-swap-caef92 | medium | boolean_operator_swap | src/click/core.py:2814 | 4 | yes |
| click-boolean-operator-swap-29139e | medium | boolean_operator_swap | src/click/shell_completion.py:499 | 2 | yes |
| click-boolean-operator-swap-457bef | hard | boolean_operator_swap | src/click/types.py:896 | 1 | yes |
| click-off-by-one-c3d611 | medium | off_by_one | src/click/utils.py:75 | 2 | yes |
| click-off-by-one-c238d4 | hard | off_by_one | src/click/formatting.py:161 | 1 | yes |
| click-return-bool-flip-e60f4c | easy | return_bool_flip | src/click/types.py:609 | 6 | yes |
