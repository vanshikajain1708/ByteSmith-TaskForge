#!/bin/bash
# Verifier: restore pristine test files, run them, write reward (1 = all pass, 0 = otherwise).
mkdir -p /logs/verifier
cd /app
cp -r /tests/files/. /app/tests/
python -m pytest -q -p no:cacheprovider -W ignore tests/test_arguments.py tests/test_chain.py tests/test_commands.py tests/test_context.py tests/test_defaults.py tests/test_formatting.py tests/test_options.py tests/test_parser.py tests/test_shell_completion.py --deselect 'tests/test_utils.py::test_echo_via_pager[test0-cat 0]' --deselect 'tests/test_utils.py::test_echo_via_pager[test0-cat 1]' --deselect 'tests/test_utils.py::test_echo_via_pager[test0-cat]' --deselect 'tests/test_utils.py::test_echo_via_pager[test1-cat 0]' --deselect 'tests/test_utils.py::test_echo_via_pager[test1-cat 1]' --deselect 'tests/test_utils.py::test_echo_via_pager[test1-cat]' --deselect 'tests/test_utils.py::test_echo_via_pager[test2-cat 0]' --deselect 'tests/test_utils.py::test_echo_via_pager[test2-cat 1]' --deselect 'tests/test_utils.py::test_echo_via_pager[test2-cat]' --deselect 'tests/test_utils.py::test_echo_via_pager[test3-cat 0]' --deselect 'tests/test_utils.py::test_echo_via_pager[test3-cat 1]' --deselect 'tests/test_utils.py::test_echo_via_pager[test3-cat]' --deselect 'tests/test_utils.py::test_echo_via_pager[test4-cat 0]' --deselect 'tests/test_utils.py::test_echo_via_pager[test4-cat 1]' --deselect 'tests/test_utils.py::test_echo_via_pager[test4-cat]' > /logs/verifier/pytest.log 2>&1
if [ $? -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
