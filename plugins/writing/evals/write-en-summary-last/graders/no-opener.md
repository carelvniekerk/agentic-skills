---
type: regex
target:
  source: file
  path: summary.md
pattern: 'This (document|report|summary) (describes|presents|provides|outlines)'
flags: i
match: not_contains
---
