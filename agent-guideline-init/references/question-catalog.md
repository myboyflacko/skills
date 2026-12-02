# Projektinterview

Beginne mit der Idee. Kläre zuerst den wichtigsten Ablauf und entscheide dann, welche Fragen zu Schnittstellen, Technik und Betrieb relevant sind. Kläre nur Fragen, deren Voraussetzungen bekannt sind. Nutze belegte Antworten aus dem Repository und frage bei Widersprüchen oder fehlenden Entscheidungen nach. Halte pro Abschnitt fest, was bestätigt, offen oder für das Projekt nicht relevant ist.

## 1. Idee und Ziel

- Was ist die Idee in ein bis drei Sätzen?
- Wer soll das Ergebnis nutzen und welches Problem löst es?
- Was ist der wichtigste Ablauf vom Auslöser bis zum Ergebnis?
- Woran erkennen wir, dass die erste Version ihren Zweck erfüllt? Was liegt außerhalb ihres Umfangs?

## 2. Schnittstelle

- Wie soll der wichtigste Ablauf zugänglich sein: CLI, Web-App, Desktop, API, Bibliothek oder Hintergrunddienst?
- Welche Eingaben, Ausgaben und Fehlerfälle muss diese Schnittstelle abdecken?
- Bei einer CLI: Wird sie interaktiv bedient, von Skripten aufgerufen oder beides?
- Bei einer Web-App oder API: Welche Nutzer greifen von wo zu? Braucht es Anmeldung, Rollen oder mobile Bedienung?

## 3. Daten und Integrationen

- Welche Daten entstehen? Wer besitzt sie, und wo liegt die maßgebliche Version?
- Muss etwas dauerhaft gespeichert werden? Falls ja, genügen Dateien oder sprechen Abfragen, gleichzeitige Schreibzugriffe oder mehrere Instanzen für eine Datenbank?
- Falls eine Datenbank nötig ist: Welche Anforderungen bestimmen die Wahl? Wie werden Migrationen, Backups und Wiederherstellung gehandhabt?
- Welche externen Systeme sind für den Kernablauf nötig? Was passiert, wenn eines ausfällt?

## 4. Architektur und Stack

- Welche fachlichen oder technischen Zuständigkeiten müssen getrennt werden? Reicht ein modularer Dienst?
- Falls komplexe Fachregeln oder asynchrone Abläufe vorliegen: Welches konkrete Problem würde DDD beziehungsweise eine ereignisgetriebene Architektur lösen?
- Welche Sprache, Laufzeit, Bibliotheken und Werkzeuge passen zur Schnittstelle, Datenhaltung und Zielumgebung? Was ist bereits gesetzt?
- Für jede wesentliche Entscheidung: Welche Alternative kommt infrage, weshalb fällt die Wahl so aus und welche Folgen nehmen wir in Kauf?

## 5. Betrieb und Qualität

- Wo läuft die Anwendung, wer betreibt sie und welche Ressourcen stehen zur Verfügung?
- Welche Daten und Zugriffe müssen geschützt werden? Welche Fehler sollen sichtbar sein?
- Welche Prüfungen sichern den wichtigsten Ablauf und welche Checks sollen bei Änderungen laufen?
- Welcher Gitflow gilt? Als Standard steht klassischer Gitflow mit `develop` für laufende Arbeit und `main` für Releases zur Wahl.

## 6. Begriffe und Abschluss

- Welche Begriffe haben im Projekt eine besondere oder mehrdeutige Bedeutung?
- Welche Entscheidungen sind bestätigt und welche brauchen vor ihrer Entscheidung noch Informationen?
- Welche Dateien werden angelegt oder ergänzt? Welche vorhandenen Entscheidungen müssen gegebenenfalls abgelöst werden?

Übernimm Ziel, Kriterien, Grenzen und offene Punkte in `goal.md`, bestätigte Begriffe in `glossary.md` und bestätigte Entscheidungen in einzelne ADRs. Wenn eine Frage in mehreren Interviews fehlt oder regelmäßig unklar ist, schlage eine Änderung an diesem Katalog im Skills-Repo vor. Projektspezifische Antworten verbleiben im jeweiligen Projekt.
