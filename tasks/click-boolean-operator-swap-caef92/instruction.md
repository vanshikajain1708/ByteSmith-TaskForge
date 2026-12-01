# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_context.py::test_propagate_show_default_setting` (Assertion...)
- `tests/test_formatting.py::test_global_show_default` (AssertionError: a...)
- `tests/test_options.py::test_hide_false_default_boolean_flag_value[False]`
- `tests/test_options.py::test_show_true_default_boolean_flag_value` (Ass...)

The problem is located somewhere in `src/click/core.py`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
