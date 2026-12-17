# Test conventions

- Use the `client` and `project` fixtures from `conftest.py`; never open a database by hand.
- Name each test after the behaviour it checks: `test_<what happens>`, e.g.
  `test_duplicate_project_is_rejected`, not `test_create_project_2`.
- One behaviour per test; check the status code first, then the body.
- Put tests for a new feature in a new file named after the feature.
