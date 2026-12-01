# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_options.py::test_callback_validates_prompt` (AssertionError...)
- `tests/test_termui.py::test_choices_list_in_prompt` (AssertionError: as...)
- `tests/test_termui.py::test_confirmation_prompt[Confirm Password-password\npassword\n-None-password]`
- `tests/test_termui.py::test_confirmation_prompt[True-password\npassword-None-password]`
- `tests/test_termui.py::test_file_prompt_default_format[file_kwargs0]` (...)
- ...and 7 more

The problem is located in `src/click/core.py`, in `consume_value`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
