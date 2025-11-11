import pandas as pd
import numpy as np
from itertools import combinations

class NutzwertanalysePaarvergleich:
    def __init__(self, alternativen, kriterien, gewichtungen):
        """
        Initialisiert die Nutzwertanalyse mit paarweisem Vergleich
        
        Parameters:
        - alternativen: Liste der zu bewertenden Alternativen
        - kriterien: Liste der Bewertungskriterien
        - gewichtungen: Dictionary mit Kriterium -> Gewichtung (Summe sollte 1.0 sein)
        """
        self.alternativen = alternativen
        self.kriterien = kriterien
        self.gewichtungen = gewichtungen
        
        # Vergleichsmatrix für jedes Kriterium
        self.vergleiche = {
            kriterium: pd.DataFrame(0, index=alternativen, columns=alternativen)
            for kriterium in kriterien
        }
        
    def vergleiche_paar(self, alternative1, alternative2, kriterium, ist_besser):
        """
        Vergleicht zwei Alternativen für ein Kriterium
        
        Parameters:
        - alternative1, alternative2: Die zu vergleichenden Alternativen
        - kriterium: Das Bewertungskriterium
        - ist_besser: True wenn alternative1 besser ist, False wenn alternative2 besser ist
        """
        if ist_besser:
            # alternative1 ist besser
            self.vergleiche[kriterium].loc[alternative1, alternative2] = 1
            self.vergleiche[kriterium].loc[alternative2, alternative1] = 0
        else:
            # alternative2 ist besser
            self.vergleiche[kriterium].loc[alternative1, alternative2] = 0
            self.vergleiche[kriterium].loc[alternative2, alternative1] = 1
    
    def fuehre_alle_vergleiche_durch(self, bewertungs_funktion):
        """
        Führt automatisch alle paarweisen Vergleiche durch
        
        Parameters:
        - bewertungs_funktion: Funktion(alt1, alt2, kriterium) -> True/False
        """
        for kriterium in self.kriterien:
            for alt1, alt2 in combinations(self.alternativen, 2):
                ist_besser = bewertungs_funktion(alt1, alt2, kriterium)
                self.vergleiche_paar(alt1, alt2, kriterium, ist_besser)
    
    def berechne_punktzahlen(self):
        """Berechnet die Punktzahlen aus den paarweisen Vergleichen"""
        punktzahlen = pd.DataFrame(
            index=self.alternativen,
            columns=self.kriterien,
            dtype=float
        )
        
        for kriterium in self.kriterien:
            # Summe der Punkte pro Alternative für dieses Kriterium
            for alternative in self.alternativen:
                punktzahlen.loc[alternative, kriterium] = \
                    self.vergleiche[kriterium].loc[alternative].sum()
        
        return punktzahlen
    
    def berechne_nutzwert(self):
        """Berechnet den gewichteten Nutzwert für jede Alternative"""
        punktzahlen = self.berechne_punktzahlen()
        
        # Normalisierung pro Kriterium (0-1 Skala)
        normalisiert = punktzahlen.copy()
        for kriterium in self.kriterien:
            max_punkte = punktzahlen[kriterium].max()
            if max_punkte > 0:
                normalisiert[kriterium] = punktzahlen[kriterium] / max_punkte
            else:
                normalisiert[kriterium] = 0
        
        # Gewichtete Summe berechnen
        nutzwerte = pd.Series(index=self.alternativen, dtype=float)
        
        for alternative in self.alternativen:
            summe = 0
            for kriterium in self.kriterien:
                gewicht = self.gewichtungen[kriterium]
                wert = normalisiert.loc[alternative, kriterium]
                summe += gewicht * wert
            nutzwerte[alternative] = summe
            
        return nutzwerte
    
    def zeige_vergleichsmatrizen(self):
        """Zeigt alle Vergleichsmatrizen an"""
        print("\n=== Paarweise Vergleichsmatrizen ===")
        print("(1 = Zeile ist besser, 0 = Spalte ist besser)\n")
        for kriterium in self.kriterien:
            print(f"\n{kriterium}:")
            print(self.vergleiche[kriterium])
    
    def zeige_ergebnis(self):
        """Zeigt die vollständige Auswertung"""
        punktzahlen = self.berechne_punktzahlen()
        nutzwerte = self.berechne_nutzwert()
        
        # Ergebnistabelle erstellen
        ergebnis = punktzahlen.copy()
        ergebnis['Nutzwert'] = nutzwerte
        ergebnis = ergebnis.sort_values('Nutzwert', ascending=False)
        
        self.zeige_vergleichsmatrizen()
        
        print("\n=== Gewichtungen ===")
        for krit, gew in self.gewichtungen.items():
            print(f"{krit}: {gew*100:.1f}%")
        
        print("\n=== Punktzahlen aus Paarvergleichen ===")
        print(punktzahlen)
        
        print("\n=== Endergebnis (sortiert) ===")
        print(ergebnis)
        print(f"\n🏆 Beste Alternative: {nutzwerte.idxmax()} mit Nutzwert {nutzwerte.max():.3f}")
        
        return ergebnis


# Beispiel: Auswahl eines Laptops
if __name__ == "__main__":
    # Definition
    laptops = ["Laptop A", "Laptop B", "Laptop C"]
    kriterien = ["Preis", "Leistung", "Akkulaufzeit", "Gewicht", "Display"]
    gewichtungen = {
        "Preis": 0.25,
        "Leistung": 0.30,
        "Akkulaufzeit": 0.20,
        "Gewicht": 0.15,
        "Display": 0.10
    }
    
    # Nutzwertanalyse erstellen
    nwa = NutzwertanalysePaarvergleich(laptops, kriterien, gewichtungen)
    
    # Binäre paarweise Vergleiche (True = erste Alternative ist besser, False = zweite ist besser)
    
    # Preis (günstiger ist besser)
    nwa.vergleiche_paar("Laptop A", "Laptop B", "Preis", True)   # A günstiger als B
    nwa.vergleiche_paar("Laptop A", "Laptop C", "Preis", True)   # A günstiger als C
    nwa.vergleiche_paar("Laptop B", "Laptop C", "Preis", False)  # C günstiger als B
    
    # Leistung
    nwa.vergleiche_paar("Laptop A", "Laptop B", "Leistung", False)  # B besser als A
    nwa.vergleiche_paar("Laptop A", "Laptop C", "Leistung", False)  # C besser als A
    nwa.vergleiche_paar("Laptop B", "Laptop C", "Leistung", True)   # B besser als C
    
    # Akkulaufzeit
    nwa.vergleiche_paar("Laptop A", "Laptop B", "Akkulaufzeit", True)   # A besser als B
    nwa.vergleiche_paar("Laptop A", "Laptop C", "Akkulaufzeit", False)  # C besser als A
    nwa.vergleiche_paar("Laptop B", "Laptop C", "Akkulaufzeit", False)  # C besser als B
    
    # Gewicht (leichter ist besser)
    nwa.vergleiche_paar("Laptop A", "Laptop B", "Gewicht", True)   # A leichter als B
    nwa.vergleiche_paar("Laptop A", "Laptop C", "Gewicht", True)   # A leichter als C
    nwa.vergleiche_paar("Laptop B", "Laptop C", "Gewicht", False)  # C leichter als B
    
    # Display
    nwa.vergleiche_paar("Laptop A", "Laptop B", "Display", False)  # B besser als A
    nwa.vergleiche_paar("Laptop A", "Laptop C", "Display", False)  # C besser als A
    nwa.vergleiche_paar("Laptop B", "Laptop C", "Display", True)   # B besser als C
    
    # Ergebnis anzeigen
    ergebnis = nwa.zeige_ergebnis()