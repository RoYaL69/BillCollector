# Amazon.de: Rechnungs-PDFs gesammelt laden

Das Rezept sammelt Rechnungs-PDFs über mehrere Seiten des in Amazon gewählten **Bestellzeitraums**. Bestellübersichten, Gutschriften und „Rechnung anfordern“ werden nicht übernommen. Pro Lauf wird dieselbe Dokument-ID nur einmal geladen. Login und Zweitfaktor bleiben manuell. Das Rezept importiert nichts in Paperless.

## Einrichten

1. Kopiere [das Rezept](../apps/recipes_playwright/recipe-pw__amazon_de.yaml) in den eingebundenen Rezeptordner (Standard: `apps/recipes/` auf dem Host). Der Dateiname bleibt `recipe-pw__amazon_de.yaml`. Für eine neue Instanz siehe [Quickstart](QUICKSTART.md).
2. Lege unter **Tasks** den Service `amazon_de` an. Wenn du das Konto `Privat` nennst, heißt der passende Tresoreintrag `amazon_de Privat`. Falls deine Installation den Eintrag voraussetzt, speichere ihn nur im privaten Bitwarden-/Vaultwarden-Tresor. Das Rezept liest keine Logindaten aus der YAML.
3. Nutze einen Download-Ordner, den Paperless nicht überwacht, und lass den Zeitplan aus. Klicke **Run now**.

## Einen Zeitraum abrufen

1. Öffne beim pausierten Lauf die BillCollector-Live-Ansicht und melde dich bei Bedarf direkt in Amazon an. Passwort und Einmalcode gehören nicht in GitHub oder Logs.
2. Wähle in **Meine Bestellungen** den gewünschten Zeitraum (z. B. **letzte 30 Tage** oder ein früheres Jahr). Lass die **erste Seite** geöffnet. Setze den Lauf fort; einzelne Rechnungsmenüs musst du nicht öffnen.
3. Prüfe die Ergebnisse unter **Downloads**. Auf dem Host ist der Standardordner `apps/Downloads/`. Ein PDF gilt erst nach erfolgreichem Lauf und Prüfung der Datei als abgerufen.

Der Lauf ist auf 12 Seiten, 120 Bestellungen und 80 PDF-Dateien begrenzt. Ist der Zeitraum zu groß oder sieht die Seite unerwartet aus, bricht das Rezept ab, statt still einen unvollständigen Abruf zu melden. Es lädt nur PDFs herunter, die Amazon im Rechnungsmenü direkt anbietet. Ein erneuter Lauf kann bereits vorhandene Rechnungen erneut anbieten.

## Teststand

Der lokale Chromium-Test benutzt den echten BillCollector-Downloadschritt und simulierte Amazon-Seiten. Er prüft mehrere Seiten, Duplikate, das Auslassen von Bestellübersichten sowie den Abbruch bei Navigationsschleifen, Fehlerantworten, geändertem Zeitraum und ungültigen PDFs.

```bash
PYTHONPATH=apps python tests/check_amazon_de_batch.py
```

Der vollständige Sammelabruf in einem echten Amazon-Konto mit BillCollector ist noch nicht bestätigt.
