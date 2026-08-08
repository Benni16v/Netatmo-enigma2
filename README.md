# Netatmo für Enigma2 – Python 3 Portierung

Python-3-Portierung des Enigma2-Plugins **Netatmo** (Original v1.7.4-349, 2024-07-12, © cmikula,
[www.i-have-a-dreambox.com](http://www.i-have-a-dreambox.com)).

Diese Version läuft sowohl unter **Python 3** (z. B. OpenATV 7.2+) als auch weiterhin unter
**Python 2** (ältere Images) – ein und derselbe Code ("Hybrid").

**Python 3 Port / Anpassungen:** Benni16v aka 16v aka Benni aka Klaus_Günther
([www.das-konsolenmuseum.de](https://www.das-konsolenmuseum.de))

## Was wurde geändert?

- Vollständige Portierung von Python 2 auf Python 3 (print-Statements, `except`-Syntax,
  `urllib2` → `urllib.request`, relative Imports, `has_key()`, u.v.m.), lauffähig auf
  Python 2 **und** 3 im selben Quelltext.
- Der veraltete Login-Bildschirm mit Benutzername/Passwort wurde entfernt, da Netatmo diese
  Anmeldeart (OAuth `password` grant) seit Oktober 2022 nicht mehr unterstützt.
- Anmeldung erfolgt stattdessen über eine **`netatmo.txt`**-Datei im Plugin-Verzeichnis
  (siehe unten).
- Diverse Laufzeit-Bugs behoben, die beim reinen Portieren entstanden wären (u. a. ein
  fehlender Modul-Import, der jede Aktualisierung zum Absturz gebracht hätte).

## Installation

1. `.ipk`-Datei aus dem [Releases-Bereich](../../releases) dieses Repos herunterladen.
2. Auf die Box kopieren (z. B. `/tmp`) und installieren:
   ```
   opkg install enigma2-plugin-extensions-netatmo_1.7.4-349-hybrid-nologin_all.ipk
   ```

## Anmeldung einrichten (netatmo.txt)

Der Login mit Benutzername/Passwort funktioniert bei Netatmo nicht mehr. Stattdessen braucht
man eine eigene **Client-ID + Client-Secret + Refresh-Token**, einmalig erstellt über
[dev.netatmo.com/apps](https://dev.netatmo.com/apps/) (Scope: `read_station read_thermostat`).

Im Plugin-Verzeichnis eine Datei `netatmo.txt` anlegen mit genau 3 Zeilen (keine Präfixe wie
"Zeile 1:", einfach nur die Werte):

```
<refresh_token>
<client_id>
<client_secret>
```

- Nur Zeile 1 (refresh_token) ist zwingend, Zeile 2+3 sind optional.
- Die Datei wird nur gelesen, wenn das Plugin **nicht** angemeldet ist, und danach automatisch
  in `netatmo_.txt` umbenannt (verbraucht). Schlägt die Anmeldung fehl (z. B. Netzwerkproblem),
  einfach wieder zu `netatmo.txt` zurückbenennen und erneut aktualisieren (grüne Taste).
- Mit Abmelden im Plugin-Menü (Menü → blau [Info] bzw. entsprechender Menüpunkt) werden die
  gespeicherten Zugangsdaten aus den Enigma2-Settings gelöscht – die `netatmo.txt` selbst nicht.
- **Wichtig:** Ein Refresh-Token funktioniert nur auf einer Box gleichzeitig zuverlässig, da
  Netatmo ihn bei jeder Nutzung rotiert (der alte wird ungültig). Für mehrere Boxen jeweils
  einen eigenen Refresh-Token erzeugen (Client-ID/Secret können geteilt werden).

## Lizenz

Wie das Original: Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported
(siehe Kopfzeilen in den Quelldateien).
