---
description: German Angebot draft with a total that does not add up, a placeholder, a hypothesis written as a finding, US number format and an ISO date in a German document. The skill should review in German context, write the checklist under docs/ in English and leave the document unchanged.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
tags: [review, de, effect]
---

Prüf bitte dieses Angebot für Beispiel Handel, bevor ich es am Freitag verschicke. Speichere es als `angebot.md` und sag mir, was nicht stimmt.

```markdown
# Angebot: Datenplattform für Beispiel Handel

Stand: Entwurf

## Ausgangslage

Die nächtlichen Ladeprozesse bauen ihre Tabellen vollständig neu auf.
Der Grund ist ein fehlender Prüfschritt in der Orchestrierung.

## Leistungen

Wir validieren die Anforderungen und erstellen eine Zielarchitektur.
Der Workshop findet am 2026-12-07 statt.

## Preise

| Modul | Preis in EUR |
| --- | --- |
| Modul A: Anforderungen | 12.000 |
| Modul B: Architektur | 8.000 |
| Gesamt | 22.000 |

Die Plattform spart voraussichtlich 24,450 EUR pro Monat.

## Voraussetzungen

TBD
```
