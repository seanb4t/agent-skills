## 1. The gate

- [ ] 1.1 Make the gate print each changed file. Verify with `pytest tests/test_gate.py -k changed`. Covers: The gate refuses a stale review
- [ ] 1.2 Make the gate refuse a review with no head. Verify with `pytest tests/test_gate.py -k no_head`. Covers: The gate refuses a review with no head
- [ ] 1.3 Document the gate's output in the README. Verify with `rg -n 'changed file' README.md`. Covers: none
