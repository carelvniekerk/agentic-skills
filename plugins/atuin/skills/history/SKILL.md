---
name: history
description: Look up the user's own terminal history through Atuin by running the atuin:shell-history agent on a question, such as how a command was run before or why one typed in the terminal failed. Invoked as /atuin:history followed by the question.
argument-hint: "[what to look up]"
disable-model-invocation: true
context: fork
agent: atuin:shell-history
---

Look up this in the user's Atuin shell history and report what is recorded there:

$ARGUMENTS

Follow your standing rules.
If the question is empty, return the five most recent commands the user typed.
