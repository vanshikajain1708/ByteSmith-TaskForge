# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_utils.py::test_make_default_short_help[-equal length, no dot]`
- `tests/test_utils.py::test_make_default_short_help[no-wrap mark-equal length, no dot]`

The problem is located somewhere in `src/click/utils.py`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
