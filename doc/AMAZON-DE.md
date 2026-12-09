# Amazon.de: Erste Rechnung mit BillCollector laden

Der Pilot lädt Rechnungs-PDFs aus **einer von dir ausgewählten Bestellung**. Er blättert nicht durch die gesamte Historie und importiert nichts in Paperless. Eine echte Rechnung ließ sich bei Amazon im Browser als PDF speichern; die Download-Funktion von BillCollector hat zwei lokale PDF-Testdateien aus einer Vorschau gespeichert und Duplikate sowie die Bestellübersicht ausgelassen. Ein kompletter BillCollector-Lauf gegen ein Live-Konto steht noch aus.

## 1. Rezept installieren

Wenn BillCollector bereits läuft, kopiere [das Rezept](../apps/recipes_playwright/recipe-pw__amazon_de.yaml) in den eingebundenen Rezeptordner. In der Standard-Compose-Konfiguration ist das auf dem Host `apps/recipes/` (im Container `/apps/recipes`). Der Dateiname bleibt `recipe-pw__amazon_de.yaml`. Das Rezept kann dort ohne Image-Neubau verwendet werden. Für eine neue Installation siehe [Quickstart](QUICKSTART.md). Nutze für den ersten Lauf einen Download-Ordner, den Paperless nicht überwacht.

## 2. Task anlegen und einmal starten

1. Lege in **Tasks** einen Task mit dem Service `amazon_de` an. Wenn du das Konto `Privat` nennst, lautet der passende Tresoreintrag `amazon_de Privat`.
2. Falls der Daemon beim Task-Start den passenden Tresoreintrag voraussetzt, lege ihn in deinem privaten Bitwarden-/Vaultwarden-Tresor an, auf den BillCollector über die interne `bw serve`-API zugreift. Der Pilot befüllt die Amazon-Anmeldung nicht automatisch. **Passwort und Zweitfaktor gehören weder in die YAML-Datei noch in GitHub oder Logs.**
3. Lass den Zeitplan aus und klicke **Run now**. Beim pausierten Schritt öffne die Live-Ansicht (**noVNC**) im BillCollector. Melde dich dort bei Amazon an, falls nötig, und gib den Einmalcode direkt auf der Amazon-Seite ein.
4. Öffne in **Meine Bestellungen** bei einer Bestellung des Testmonats **Rechnung**. Sobald ein direkter PDF-Link sichtbar ist und der Lauf fortgesetzt wird, soll das Rezept die Rechnung speichern. Gibt es nur **Bestellübersicht** oder **Rechnung anfordern**, ist das kein PDF-Treffer. Das Rezept fordert keine Rechnung beim Verkäufer an.

## 3. Ergebnis prüfen

Öffne **Downloads** in BillCollector. Im Standard-Setup liegen die Dateien auf dem Host in `apps/Downloads/`. Der Test ist erst erfolgreich, wenn dort ein lesbares Rechnungs-PDF zur ausgewählten Bestellung liegt. Bleibt der Lauf am Rechnungsmenü hängen, prüfe, ob Amazon einen echten PDF-Link anbietet. Wurde nur eine Vorschau geöffnet oder steht der Lauf auf Fehler, ist der Download nicht bestätigt. Lass Zeitplan und Paperless-Anbindung bis zur Bestätigung aus.

Ältere Bestellungen wählst du über den Zeitraum in **Meine Bestellungen** genauso aus. Ein Sammelabruf über mehrere Bestellungen oder Seiten ist noch nicht Teil dieses Piloten.
