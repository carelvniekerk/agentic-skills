---
type: regex
target:
  source: file
  path: memo.md
pattern: '\b(?:3[4-9]|4[0-9]|5[0-9]|60) ?(?:%|percent)'
flags: i
match: not_contains
weight: 2
---
