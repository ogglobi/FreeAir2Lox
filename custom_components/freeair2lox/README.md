# FreeAir2Lox Home Assistant Integration

Diese Integration verbindet deine FreeAir 100 Lüftungsanlage mit Home Assistant über die FreeAir2Lox-Bridge.

## Installation

1. Kopiere den Ordner `custom_components/freeair2lox` in dein HA-Config-Verzeichnis:
   ```
   /config/custom_components/freeair2lox/
   ```

2. Starte Home Assistant neu

3. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen**

4. Suche nach "FreeAir2Lox" und füge sie hinzu

5. Gib ein:
   - **Host:** `192.168.10.214` (oder deine Container-IP)
   - **API-Key:** `775b1c72-c87b-4309-981a-fe774fcc0608`

## Verfügbare Entitäten

Pro FreeAir-Gerät werden folgende Entitäten erstellt:

### Sensoren
- Außentemperatur, Zulufttemperatur, Ablufttemperatur, Fortlufttemperatur
- CO₂-Gehalt
- Luftfeuchtigkeit (Zuluft/Abluft/Außen)
- Luftstrom (m³/h)
- Lüfter-RPM (Zu-/Abluft)
- Signalstärke (RSSI)
- Betriebsstunden & Filter-Betriebsstunden
- Luftdruck & Luftdichte

### Selects
- **Komfort-Level** (1-4): Minimal bis Hoch
- **Betriebsmodus**: Auto, Manual, Party, Away

### Numbers
- **Lüfterstufe** (0-5): Direkte Steuerung der Lüftergeschwindigkeit

### Binary Sensors
- **Fehler**: Zeigt an ob ein Fehler vorliegt
- **Filter voll**: Warnt wenn der Filter gewechselt werden muss

## Konfiguration

Die Integration pollt alle 60 Sekunden die API. Du kannst das Intervall in der `const.py` anpassen:

```python
SCAN_INTERVAL = 60  # Sekunden
```

## Bekannte Einschränkungen

⚠️ **Steuerbefehle (Select/Number)** benötigen aktuell noch eine Session-basierte Authentifizierung. Der API-Key funktioniert nur für Leseoperationen (GET). Für volle Steuerung müssen wir den Patch erweitern oder einen Login-Flow implementieren.

## Support

Bei Fragen oder Problemen erstelle ein Issue auf GitHub: https://github.com/ogglobi/FreeAir2Lox