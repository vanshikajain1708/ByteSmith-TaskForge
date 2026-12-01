# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_basic.py::test_boolean_conversion[0-False]` (AssertionError...)
- `tests/test_basic.py::test_boolean_conversion[f-False]` (AssertionError...)
- `tests/test_basic.py::test_boolean_conversion[false-False]` (AssertionE...)
- `tests/test_basic.py::test_boolean_conversion[n-False]` (AssertionError...)
- `tests/test_basic.py::test_boolean_conversion[no-False]` (AssertionErro...)
- ...and 1 more

The problem is located in `src/click/types.py`, in `convert`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
