# Fix a regression in Click

The Click command line library is checked out at `/app` (source in `/app/src/click`).
A recent change introduced a regression: behaviour that used to work is now broken,
and these tests currently fail:

- `tests/test_arguments.py::test_nested_subcommand_help` (AssertionError:...)
- `tests/test_arguments.py::test_subcommand_help` (AssertionError: assert...)
- `tests/test_chain.py::test_chaining_with_options` (assert not SystemExi...)
- `tests/test_commands.py::test_aliased_command_canonical_name` (Assertio...)
- `tests/test_commands.py::test_base_command` (assert SystemExit(2) is None)
- ...and 9 more

The problem is located in `src/click/parser.py`, in `__init__`.

## Your task

Find the root cause and fix it in the library source code.

## Rules

- Change only files under `/app/src/click`. Do not modify the tests.
- Make the failing tests pass without breaking the rest of the test suite.
- Keep the fix minimal and in the style of the surrounding code.
