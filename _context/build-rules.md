# Build rules for each issue

- Read `_context/plan.md` first, then `src/marking/contracts.py`. Web issues also read `web/src/shared/`.
- Work only in your own worktree. Change only the files that your issue owns, plus your own test files.
- Do not change the contracts, the fixtures, `web/src/shared/`, `package.json`, `pyproject.toml` or `_context/`.
  If one of them is wrong, work around it if you can, and describe the fault in your report.
- Python tests: `tests/test_<module>.py`. Web tests: beside the component.
- Write simple code with few layers. Test behaviour, not wording or markup.
- Never put the answer key, planned mistakes or expected marks where the marker can read them.
- No GitHub, no pushes, no API keys, no new network services. Do not read folders outside this project.
- Text on screen and in documents: short sentences, active voice, plain British English. No real pupils' names or work.
- Before you finish: run `./check.sh`. It must end with `ALL CHECKS PASS`. Then commit on your branch.
- End each commit message with `Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>`.
- Report in under 200 words: what works, what you ran and its result, and what is not done or not certain.
