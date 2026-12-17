---
type: regex
target: { source: file, path: exploration/explore.md }
pattern: '^\| *(stores|adds|hard) *\| *yes'
flags: m
match: not_contains
---
