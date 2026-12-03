# Projektinterview

Beginne mit der Idee. Kläre zuerst den wichtigsten Ablauf und entscheide dann, welche Fragen zu Schnittstellen, Technik und Betrieb relevant sind. Kläre nur Fragen, deren Voraussetzungen bekannt sind. Nutze belegte Antworten aus dem Repository und frage bei fehlenden Entscheidungen oder ungelösten Widersprüchen nach, die das Ergebnis wesentlich verändern. Halte pro Abschnitt fest, was bestätigt, offen oder für das Projekt nicht relevant ist.

## 1. Idee und Ziel

- Was ist die Idee in ein bis drei Sätzen?
- Wer soll das Ergebnis nutzen und welches Problem löst es?
- Was ist der wichtigste Ablauf vom Auslöser bis zum Ergebnis?
- Was liegt außerhalb des Umfangs der ersten Version?

### Erfolgskriterien

- Welchen konkreten Ablauf muss die Zielgruppe vom Start bis zum Ergebnis schaffen?
- Welches beobachtbare Ergebnis zeigt, dass dieser Ablauf gelungen ist?
- Unter welchen Bedingungen soll das gelten? Gibt es einen relevanten Fehlerfall, der ebenfalls überprüfbar sein muss?
- Gibt es eine messbare Anforderung, etwa an Zeit oder Ressourcen? Halte Zielwert und Messbedingungen fest, sobald sie bestätigt sind.
- Wie prüfen wir das Ergebnis, etwa mit einem manuellen Szenario, einem reproduzierbaren Test oder einer Messung?

Formuliere wenige überprüfbare Kriterien für die erste Version. Verwende pro Kriterium das Muster **Ausgangslage → Aktion → erwartetes Ergebnis → Prüfung**. Halte bestätigte Kriterien in der vorhandenen Zieldokumentation oder in `goal.md` fest. Markiere fehlende Zielwerte oder Prüfbedingungen als offen und prüfe sie am Ende des Interviews erneut.

Beispiel für einen Datei-Editor: **Eine vorhandene Textdatei im Projekt öffnen → Text ändern und speichern → beim erneuten Öffnen steht die Änderung in derselben Datei → den Ablauf mit einer Testdatei nachvollziehen.**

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
- Welche Prüfungen sichern den wichtigsten Ablauf und welche Checks sollen bei Änderungen laufen? Prüfe vorhandene Kommandos für Tests, Lint und Typprüfung in Dokumentation, Skripten und CI.
- Welche Branch- und Commit-Regeln gelten? Nutze die vorhandene Projektpraxis. Falls neue Branches vorgesehen sind, kläre die genaue Basis-Referenz und bei Bedarf das Vorgehen, wenn sie fehlt.

## 6. Begriffe und Abschluss

- Welche Begriffe haben im Projekt eine besondere oder mehrdeutige Bedeutung?
- Welche Entscheidungen sind bestätigt und welche brauchen vor ihrer Entscheidung noch Informationen?
- Welche Dateien werden angelegt oder ergänzt? Welche vorhandenen Entscheidungen müssen gegebenenfalls abgelöst werden?

Übernimm Ziel, Kriterien, Grenzen und offene Punkte in die Zieldokumentation, bestätigte Begriffe ins Projektglossar und bestätigte Entscheidungen in einzelne ADRs. Wenn eine Frage in mehreren Interviews fehlt oder regelmäßig unklar ist, schlage eine Änderung an diesem Katalog im Skills-Repo vor. Projektspezifische Antworten verbleiben im jeweiligen Projekt.
