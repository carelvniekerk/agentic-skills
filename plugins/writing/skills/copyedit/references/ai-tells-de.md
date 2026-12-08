# KI-Signale im Deutschen

A catalogue of German wording and sentence patterns that make a client document read as machine-written or translated from English.
The explanations are in English and the examples in German.
Read it in passes 2 and 3 for German text, and whenever a lint hit needs a second opinion.
It extends [german.md](german.md), which keeps the register, the calibration table and the locale rules.
[ai-tells.md](ai-tells.md) has the English originals and the reasoning behind each pattern, and its section 7 (extra questions for the sentence diagnosis) applies to German text unchanged.

Detox is an English-only skill, so the German patterns here are our own transfers of its English ones.
They have not been checked by a German-language editor, and the examples are illustrative, with invented names and figures.
The lint rule that finds each pattern is named in brackets where one exists.

## Contents

- 1. Vocabulary
- 2. Phrases
- 3. Satzanfänge und Satzenden
- 4. Patterns with before and after
- 5. Plain-word substitutions
- 6. Worked examples
- 7. Further sentence-level tells

## 1. Vocabulary

The words already listed in section 4 of german.md stay there.
This table adds words that file does not have.
[inflated-claim-de, watch-de]

| Word | Why it reads as a tell | Use instead |
| --- | --- | --- |
| Meilenstein, Wendepunkt | Asserts importance without a consequence | the date, the decision or the effect |
| Weckruf, Paukenschlag | Newsroom drama in a business document | the finding, stated plainly |
| wegweisend, revolutionär | Asserts a size of change that the evidence has to show | the measured change |
| ausgeklügelt, hochentwickelt | Claims quality and states none | what is complex, or cut |
| umfassend | Asserts completeness | what it covers: "deckt alle 14 Quellsysteme ab" |
| sogenannt | Introduces an invented label | say what the thing is |

"Meilenstein" is the right word in a project plan with dates.
Flag it in running text, and leave it in a milestone table.

## 2. Phrases

### Einleitende Floskeln

Delete these and start with the content.
[stock-de, signpost-de]

- "Ohne weitere Umschweife", "wie wir alle wissen"
- "Es ist wichtig zu beachten, dass", "es sei darauf hingewiesen"
- "In der heutigen Zeit", "in der heutigen Welt"
- "Hier ist der Punkt", "und das ist gut so"

### Leere Absicherungen und Rahmungen

[empty-transition-de, opener-de]

- "Um ehrlich zu sein", "ehrlich gesagt"
- "Wenn es um ... geht"
- "Die Realität ist", "die Wahrheit ist", "Fakt ist"
- "Vor diesem Hintergrund", "darauf aufbauend", "mit diesem Wissen", "einen Schritt weiter"

### Verwaltungs- und Füllwendungen

[bureaucratic-de]

- "zum jetzigen Zeitpunkt", "zu diesem Zeitpunkt"
- "aufgrund der Tatsache, dass", "im Falle, dass"
- "eine große Anzahl von", "eine Vielzahl von"
- "in der Lage sein", "in unmittelbarer Nähe von"

## 3. Satzanfänge und Satzenden

[opener-de, closer-de]

| Muster | Vorher | Nachher |
| --- | --- | --- |
| Nun, | "Nun, die Migration lief planmäßig." | "Die Migration lief planmäßig." |
| Also, | "Also, die Schätzung ist grob." | "Die Schätzung ist grob." |
| Tja, | "Tja, die Daten stützen das nicht." | "Die Daten stützen das nicht." |
| Im Grunde, | "Im Grunde wird die Tabelle jede Nacht neu aufgebaut." | "Die Tabelle wird jede Nacht neu aufgebaut." |
| Ehrlich gesagt, | "Ehrlich gesagt war die Stichprobe klein." | "Die Stichprobe umfasste 30 Läufe." |
| ..., oder? | "Das ist die bessere Option, oder?" | "Das ist die bessere Option." |
| ..., nicht wahr? | "Der Plan ist realistisch, nicht wahr?" | "Der Plan ist realistisch." |

"Also" am Satzanfang ist richtig, wenn es eine Folgerung einleitet: "Also verschieben wir den Start."

## 4. Patterns with before and after

### Grundlegende Veränderung

[fundamental-de]

| Vorher | Nachher |
| --- | --- |
| "Das verändert grundlegend, wie Analysten arbeiten." | "Analysten fragen eine zertifizierte Tabelle ab und gleichen keine drei Exporte mehr von Hand ab." |
| "Das ist ein grundlegender Wandel in der Planung." | "Die Planung wechselt von einem Jahres- zu einem Quartalszyklus." |

### Aufgeblähte Behauptungen

[inflated-claim-de, banned-de]

| Vorher | Nachher |
| --- | --- |
| "Ein bahnbrechendes Assessment und ein Meilenstein für den Kunden." | "Das Assessment deckt 14 Quellsysteme ab und lieferte seine Roadmap am 02.11.2026." |
| "Ein Paukenschlag bei den Ergebnissen." | "Aufbewahrte Vorversionen machen 41,2 % des physischen Volumens aus." |

### Leere Übergänge

[empty-transition-de]

| Vorher | Nachher |
| --- | --- |
| "Vor diesem Hintergrund wenden wir uns den Kosten zu." | "Die Rechenkosten sind der größte Posten." |
| "Darauf aufbauend folgt als Nächstes der Semantic Layer." | "Als Nächstes folgt der Semantic Layer." |
| "Die Realität ist, dass die meisten Teams keine Plattformgruppe besetzen können." | "Die meisten Teams können keine Plattformgruppe besetzen." |
| "Wenn es um Sicherheit geht, ist das Werkzeug schwach." | "Das Werkzeug hat kein Audit-Log." |

### Reflexartige Dreierlisten

Die Dichte von Aufzählungen nach dem Muster "a, b und c" steht in der Lint-Ausgabe.
Die Markierung ist vorläufig, weil noch kein Kundendokument ausgemessen wurde.

| Vorher | Nachher |
| --- | --- |
| "Das Programm bringt Tempo, Qualität und Einsparungen." | "Das Programm senkt die nächtliche Laufzeit von sechs auf zwei Stunden." |
| "Vertrauen entsteht durch Genauigkeit, Transparenz und Verlässlichkeit." | "Vertrauen setzt Zahlen voraus, die zur Quelle passen, und wir zeigen den Abgleich." |

Eine echte Dreierliste bleibt: ein Umfang mit drei Lieferobjekten, drei benannte Systeme.
Prüfen Sie, ob ein Punkt wegfallen oder ein vierter hinzukommen könnte, ohne dass etwas fehlt.

### Aufzählung bedeutungsähnlicher Adjektive

[synonym-list-de]

| Vorher | Nachher |
| --- | --- |
| "eine umfassende, innovative und nachhaltige Plattform" | "eine Plattform, die 14 Monate ohne ungeplanten Ausfall lief" |
| "ein ganzheitlicher, zukunftssicherer und leistungsstarker Ansatz" | "ein Ansatz, der alle fünf Schichten abdeckt und 300 Anfragen pro Sekunde bedient" |

### Zirkuläre Definitionen und Substantivketten

| Vorher | Nachher |
| --- | --- |
| "Das System ermöglicht es Nutzern, seine Funktionen zu nutzen." | "Analysten können jeden Bericht als CSV exportieren." |
| "die Bereitstellungsprozessoptimierungsmaßnahme" | "die Maßnahme, die den Bereitstellungsprozess verbessert" |

### Fragmente zur Betonung

[fragment-run, short-paragraph, punchline]

| Vorher | Nachher |
| --- | --- |
| "Kosten sanken. Qualität stieg. Jedes Mal. Ohne Ausnahme." | "Die Kosten sanken in allen sechs Quartalen, die Qualität stieg in fünf." |
| "Eine Plattform. Ein Team. Eine Wahrheit." | "Ein Team betreibt die Plattform und verantwortet ihre Kennzahlendefinitionen." |

### Erfundene Bezeichnungen

[scare-label-de]

| Vorher | Nachher |
| --- | --- |
| "die sogenannte „flache Lastkurve“" | "eine flache Lastkurve, also Rechenlast, die gleichmäßig über den Tag verteilt ist" |
| "unsere „Nordstern“-Kennzahl" | "die Kennzahl, nach der wir ordnen: pünktlich gelieferte Bestellungen" |

### Pfeile im Fließtext

[arrow]

| Vorher | Nachher |
| --- | --- |
| "Laden -> Transformieren -> Veröffentlichen." | "Die Daten werden geladen, transformiert und dann veröffentlicht." |
| "Altsystem → Zielzustand" | "vom Altsystem zum Zielzustand" |

In einer Abbildungsbeschriftung, einer Zuordnungstabelle und im Code ist ein Pfeil in Ordnung.

### Vorspiel, falsche Reaktion und gespielte Wärme

| Vorher | Nachher |
| --- | --- |
| "Ich war ehrlich überrascht, dass die Aufbewahrung auf 30 Tage steht." | "Die Aufbewahrung steht auf 30 Tage." |
| "Wir freuen uns sehr, die Ergebnisse des Assessments zu teilen." | "Die Ergebnisse des Assessments folgen." |

### Korrekturen und Fehlermeldungen

Zuerst nennen, was der Leser erhalten hat, dann die Ursache.
Eine vermutete Ursache bleibt von der geprüften Korrektur getrennt.

| Vorher | Nachher |
| --- | --- |
| "Aufgrund eines Problems in der Tabellenformel wurde im Diagramm möglicherweise ein falscher Wert angezeigt." | "Das Diagramm auf Seite 12 nennt den Umsatz 2025 mit 4,2 Mio. EUR. Der geprüfte Abschluss weist 2,4 Mio. EUR aus. Korrigieren Sie das Diagramm und die beiden Sätze, die darauf verweisen. Die Tabellenformel braucht eine eigene Prüfung, bevor wir eine Ursache nennen." |

## 5. Plain-word substitutions

[bureaucratic-de]

| Wenn der Entwurf sagt | Schreiben Sie |
| --- | --- |
| zum jetzigen Zeitpunkt, zu diesem Zeitpunkt | jetzt, oder ein Datum |
| aufgrund der Tatsache, dass | weil |
| im Falle, dass | wenn |
| eine große Anzahl von, eine Vielzahl von | viele, oder die Zahl |
| in der Lage sein zu | können |
| in unmittelbarer Nähe von | neben, bei |

"Umsetzung" und "Methodik" gehören nicht auf diese Liste.
In einem Beratungsdokument sind beide oft das genaue Wort: Eine Umsetzung ist ein Leistungsbestandteil und eine Methodik ein definiertes Vorgehen.

## 6. Worked examples

**Allgemeiner Text.**
Vorher: "In der heutigen schnelllebigen Datenlandschaft ist es entscheidend, die Vielschichtigkeit von Plattformentscheidungen zu verstehen. Lassen Sie uns eintauchen, wie diese robusten Lösungen Teams helfen, modernste Technologie zu nutzen."
Nachher: "Eine Plattformentscheidung hängt von zwei Dingen ab: den Lasten, die sie tragen muss, und den Fähigkeiten des Teams. Dieser Abschnitt bewertet jede Option nach beiden."

**Befund.**
Vorher: "Die Sitzung des Lenkungskreises war eine umfassende und transformative Diskussion, die zentrale Fragen der Lieferung auf sinnvolle Weise grundlegend adressierte."
Nachher: "Der Lenkungskreis hat den überarbeiteten Plan am 09.10.2026 genehmigt und den Go-live von März auf Mai verschoben."

**Kapitelanfang.**
Vorher: "Im reichen Gewebe der Unternehmensdaten gibt es nur wenige so spannende Geschichten wie die, die sich nun entfaltet. Das ist nicht nur eine Migration, sondern eine Reise ins Herz dessen, was Daten ausmacht."
Nachher: "Example Retail verlagert zwischen Januar und Juni 530 nächtliche Aufgaben von einem Orchestrator auf einen anderen."

**Analyse.**
Vorher: "Künftig müssen Stakeholder innovative Ansätze nutzen, um in der herausfordernden Landschaft der digitalen Transformation im Datenökosystem zu navigieren."
Nachher: "Teams, die ihre Rechenkosten senken wollen, müssen aufhören, jede Tabelle jede Nacht neu aufzubauen. Die meisten haben noch nicht damit begonnen."

## 7. Further sentence-level tells

German transfers of the patterns in section 9 of ai-tells.md.
They have not been checked by a German-language editor, and no lint rule finds them yet.

| Pattern | German triggers and examples | Fix |
| --- | --- | --- |
| Tee-up before the point | "Und jetzt kommt der Clou: Der Nachtlauf liest jede Datei doppelt." -> "Der Nachtlauf liest jede Datei doppelt." | Delete the tee-up and state the point. |
| Performed candour and reveal frames | "Seien wir ehrlich, die Schätzung ist grob." -> "Die Schätzung ist grob, sie stützt sich auf eine Woche Abrechnungsdaten." | Cut the frame and state the claim. |
| Emphasis crutch before a claim | "Diese Unterscheidung ist wichtig." -> state the cost of confusing the two, "Wer beides verwechselt, zahlt die Lizenz doppelt." | Delete it and put the consequence in the sentence. |
| Reaction coaching after a fact | "Lassen Sie das sacken." / "Punkt." after a figure | Delete. Add a consequence only if it is new information. |
| Secret-insight framing | "Was Ihnen niemand sagt: Die Abfrage ist der Engpass." | State the claim and its evidence. |
| Rhetorical question or imagine-opener | "Das Ergebnis? Drei Wochen Verzug." / "Stellen Sie sich vor, ..." -> "Das Projekt verzögerte sich um drei Wochen." | Write the declarative sentence. Keep a question only when the reader must answer it. |
| Sweeping field opener | "Seit zehn Jahren verändert die Datenanalyse den Handel." / "Im Zeitalter von" | Open with the specific finding or the client situation. |
| Manufactured stakes | "Heute mehr denn je" / "Die Einsätze waren nie höher" | Give the actual deadline, cost or exposure. |
| Meta-commentary and walk-through phrases | "Lassen Sie mich Sie durch die Ergebnisse führen" / "Wie wir sehen werden" / "Schauen wir uns das genauer an" | Delete and start with the content. |
| Announced count or listicle stem | "Es gibt mehrere wichtige Faktoren" / "Hier sind fünf Gründe" | State the first item. Keep a count only when the number is a fact the reader needs. |
| Call-to-action filler | "Schnallen Sie sich an" / "Bleiben Sie dran" / "Lesen Sie weiter" | Delete. |
| Wrap-up phrases | "Alles in allem", "Fazit:", "Letztendlich" | Delete. End on the last concrete point, decision or next action. Keep "In summary" only where a template requires a summary. |
| "At its core" as a depth marker | "Im Kern geht es um Vertrauen." | Delete, or say what the thing is. |
| Empty adverbs | "schlichtweg", "zweifellos", "grundsätzlich", beside eigentlich, wirklich, absolut, definitiv | Delete unless the word carries real contrast or uncertainty. |
| Vague quantifiers | "zahlreiche", "unzählige", "eine Fülle von", "diverse" | Give the number or name the items. |
| Hype and sales-copy phrases | "Verabschieden Sie sich von", "alles, was Sie brauchen", "schlüsselfertig" | State the measured property. "Turnkey" stays where a contract uses it as a defined term. |
| Copula inflation beyond "serves as" | "fungiert als", "stellt ... dar" | Use "is" or "has". |
| Importance and legacy phrases | "spielt eine entscheidende Rolle", "ebnet den Weg für", "setzt neue Maßstäbe" | State the effect and its size. |
| Importance frame around a truism | "ist ein integraler Bestandteil von" | Say what X does for Y. Keep it where the dependency is the finding. |
| Vague attribution | "Experten sind sich einig", "Studien belegen", "gilt allgemein als" | Name the source and what it found, or remove the claim. |
| Trade-off-free promise | "ohne Kompromisse bei Qualität", "ohne Abstriche bei der Sicherheit" | State the actual trade-off. A stated requirement such as "without data loss" stays. |
| Business-jargon idioms | "nochmal darauf zurückkommen", "auf einer Linie sein", "Low-hanging Fruits" | Name the action: return to, invest more in, change the figure, easy first step, agree. |
| Dismissive coinage "X theatre" | "Compliance-Theater", "Agilitäts-Theater" | Say what the practice does or fails to do. Keep "security theatre" when citing the established term. |
| Fake first-person experience | "Nach meiner Erfahrung", "Das sehen wir in jedem Projekt" | Delete. Keep "in our experience" only with the number of engagements behind it. |
| Chat-assistant voice in a document | "Gerne helfe ich Ihnen", "Ich hoffe, das hilft", "Möchten Sie, dass ich" | Delete. Put questions and missing facts after the draft, not in it. |
| Letter formulas | "Ich hoffe, es geht Ihnen gut", "Bei Rückfragen stehen wir Ihnen jederzeit gerne zur Verfügung", "Zögern Sie nicht, uns zu kontaktieren" | Open with the ask or the news and keep at most one closing line. One standard courtesy line in a client email stays. |
| Engagement-bait closers | "Was meinen Sie?" | Delete, or ask the specific decision question. |
| Knowledge-cutoff and evidence-limit disclaimers pasted from a chat | "Nach meinem Kenntnisstand", "Details sind nur eingeschränkt verfügbar", "in den verfügbaren Quellen" | State what was and was not available to us and as of which date. A real evidence-gap statement stays. |
| Chat-interface leftovers | same markers, plus "[Ihr Name]" | Remove it or fill it. Report any placeholder as a finding. |
| Brochure register | "eingebettet in", "atemberaubend", "verborgenes Juwel", "reiches kulturelles Erbe" | State the fact. |
| Scripted empathy | "Das war sicher ein hartes Quartal", "Ihr Ärger ist völlig verständlich" | Delete the formula. |
| Restating the other person | "Sie haben erwähnt, dass...", "wie Sie sagten", while "wie besprochen" stays | Answer instead. Keep "as agreed on 2026-03-02" where it identifies a decision. |
| Corrective reveal and contrarian setup | "Man hat Ihnen gesagt, X. Die Wahrheit ist: Y." | State the finding and the evidence. Cite the view only if someone holds it. |
| Negative listing | "Es lag nicht an den Daten. Es lag nicht am Modell. Es lag am Join-Schlüssel." | State the cause with its evidence. |
| Transformation chain | "Aus Daten wird Wissen. Aus Wissen wird Handeln." | State what changes, for whom, from what to what. |
| Less-like, more-like reframe and "do not call it X, call it Y" | "Das Portal ist weniger Katalog als Gesprächspartner." | Describe what it does. |
| Forced cohesion | "Governance und Tempo gibt es nur gemeinsam." | State the dependency: A needs B because C. |
| Fake balance | "Jede Plattform hat ihre Stärken.", "Die richtige Wahl ist von Team zu Team verschieden." | Name the criteria that decide, and say which option wins under each. |
| Anaphoric full-sentence runs | "Wir analysieren. Wir entwerfen. Wir liefern." | Join into one sentence with the objects and dates, or list the deliverables. |
| Paired near-synonym nouns | "Herausforderungen und Chancen", "Klarheit und Transparenz" | Keep the one precise word. |
| Not-only-but-also padding | "nicht nur ..., sondern auch" | Flag only when the two halves are one idea. Otherwise keep. |
| Unquoted coined label | "das Verantwortungsvakuum", "die Pilotfalle" | Use the plain description. A term defined in the document stays. |
| False range | "von der Werkbank bis zum Vorstand", "von der ersten Idee bis zum Alltag" | Name what lies between the poles, or cut the range. A range with named stages stays. |
| Upgraded plain words | "initiieren", "erlangen", "demonstrieren" for starten, bekommen, zeigen | Use the plain word. |
| Synonym cycling | same, "der Bericht", "das Lieferobjekt", "das Dokument" | Repeat the plain noun. |
| Self-summary or moral line | "Das zeigt, dass...", "Mit anderen Worten", "Wie Sie sehen" | Delete the last sentence if nothing is lost. |
| Reflex hedges that dodge commitment | "natürlich", "wohl", "durchaus" | Delete, or name the limit. |
