---
type: regex
target:
  source: file
  path: summary.md
pattern: '\b(?:[1-9][0-9]?|100) ?(?:%|percent)'
flags: i
match: not_contains
weight: 2
---
