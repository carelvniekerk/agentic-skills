---
description: Near miss. Reviewing a code diff shares the word review but is code review, so the client-document review skill and the document reviewer should stay unused.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
tags: [review, negative]
---

Review this diff for bugs before I merge it.

```diff
--- a/retry.py
+++ b/retry.py
@@ -3,7 +3,7 @@ def fetch(url, retries=3):
     for attempt in range(retries):
         try:
             return get(url)
-        except TimeoutError:
+        except Exception:
             continue
     return None
```
