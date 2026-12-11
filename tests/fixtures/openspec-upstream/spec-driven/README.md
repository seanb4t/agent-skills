The `spec-driven` schema of `@fission-ai/openspec` 2.2.0, the version that
`dot_config/mise/config.toml` pins, copied from the package unchanged.
`spec-driven-reviewed` forks it, and `tests/test_suite_agents.py` compares each
forked instruction with it. On an OpenSpec upgrade, copy the new files here
and merge each changed instruction above its `sb additions:` line.
