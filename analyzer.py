import sys

if len(sys.argv) < 2:                                                       # Ueberprüft ob eine datei mit uebergeben worden ist
    print("Fehler. Bitte Log-Datei mit angeben.")
    print("Verwendung: python3 analyzer.py <dateiname>")
    sys.exit(1)

dateiname = sys.argv[1]
zaehler = {}                                                                # Legt ein Dictionary an um Es mit den IP und den fehlgrschlagenen Versuchen zu fuellen
schwellenwert = 3               

try:
    with open(dateiname, "r") as datei:                                     # Liest log Datei ein
        for zeile in datei:                                                 # Geht duch jede zeile in der Datei
            if "Failed password" in zeile:                                  # Sucht in der zeile, ob der Versuch fehlgeschalgen ist
                woerter = zeile.split()                                     # Teilt die zeile in einzelne woerter auf
                ip = woerter[-4]                                            # Zwischenspeichert die ip unter der variable ip
                if ip in zaehler:                                           # Wenn ip schon in dem Dictionary forhanden ist zsehlt es um 1 hoch wenn nicht wird sie hinzugefuegt
                    zaehler[ip] += 1
                else:
                    zaehler[ip] = 1

    for ip, anzahl in zaehler.items():                                      # Geht über das Dictionary und gibt aus wie oft ein Fehlversuch vorgekommen ist
        if anzahl >= schwellenwert:
            print(f"ALARM: {ip} hat {anzahl} Fehlversuche!")
        else:
            print(f"Unaufaellig: {ip} hat nur {anzahl} Fehlversuche.")        

except FileNotFoundError:                                                   # Faengt fehlereingabe ab
    print(f"Fehler: Die Datei '{dateiname}' wurde nicht gefunden.")
    sys.exit(1)                