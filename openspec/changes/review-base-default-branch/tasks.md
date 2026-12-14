# Tasks

## 1. Base of the review scripts

- [x] 1.1 Add tests for a base that is behind, ahead or with no remote branch. Then replace a base that is behind in `phase`, `files` and `merge`. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: A local base that is behind gives way to its remote branch; The merge records the reviewed content

## 2. Final checks

- [x] 2.1 Make sure that `mise run check` exits 0. Verify with `mise run check`. Covers: none
