# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_shell_completion.py::test_context_settings` (AssertionError...)
- `tests/test_shell_completion.py::test_full_complete[bash-env0-plain,a\nplain,b\n]`
- `tests/test_shell_completion.py::test_full_complete[bash-env1-plain,b\n]`
- `tests/test_shell_completion.py::test_full_complete[fish-env4-plain,a\nplain,b\tbee\n]`
- `tests/test_shell_completion.py::test_full_complete[fish-env5-plain,b\tbee\n]`
- ...and 5 more

The problem is located in `src/click/shell_completion.py`, in `shell_complete`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
