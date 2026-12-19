import sys

dateiname = sys.argv[1]
zaehler = {}                                # Legt ein Dictionary an um Es mit den IP und den fehlgrschlagenen Versuchen zu fuellen
schwellenwert = 3                           

with open(dateiname, "r") as datei: # Liest log Datei ein
    for zeile in datei:                     # Geht duch jede zeile in der Datei
        if "Failed password" in zeile:      # Sucht in der zeile, ob der Versuch fehlgeschalgen ist
            woerter = zeile.split()         # Teilt die zeile in einzelne woerter auf
            ip = woerter[-4]                # Zwischenspeichert die ip unter der variable ip
            if ip in zaehler:               # Wenn ip schon in dem Dictionary forhanden ist zsehlt es um 1 hoch wenn nicht wird sie hinzugefuegt
                zaehler[ip] += 1
            else:
                zaehler[ip] = 1

for ip, anzahl in zaehler.items():
    if anzahl >= schwellenwert:
        print(f"ALARM: {ip} hat {anzahl} Fehlversuche!")
    else:
        print(f"Unaufaellig: {ip} hat nur {anzahl} Fehlversuche.")                        