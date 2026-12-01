# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_shell_completion.py::test_double_dash` (AssertionError: ass...)
- `tests/test_shell_completion.py::test_hidden` (AssertionError: assert [...)

The problem is located somewhere in `src/click/shell_completion.py`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
