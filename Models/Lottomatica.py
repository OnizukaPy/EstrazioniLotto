# creiamo una classe che descrive il modello del numero
import Lib.Funtions as fn
import Lib.Funtions as fn
from Lib.Path import PATH_ESTR

from rich.console import Console
from rich.text import Text
from rich.prompt import Prompt
from rich.theme import Theme
import pandas as pd
from pathlib import Path


from dataclasses import dataclass, field
import json
from typing import Any

@dataclass
class Numero:
    valore: int
    ritardi_precedenti: list[int] = field(default_factory=list)
    indici: list[int] = field(default_factory=list)
    estrazioni: list[int] = field(default_factory=list)
    ritardo_attuale: int = 0
    k_min: float = 0
    k_max: float = 0
    distribuzione_probabilita_empirica: dict[int, float] = field(default_factory=dict)
    distribuzione_probabilita_reale: dict[int, float] = field(default_factory=dict)
    distribuzione_differenze: dict[int, float] = field(default_factory=dict)
    distribuzione_uscite: dict[int, float] = field(default_factory=dict)
    distribuzione_differenze_uscite: dict[int, float] = field(default_factory=dict)
    distribuzione_successiva: dict[int, float] = field(default_factory=dict)
    uscite_numero: list[int] = field(default_factory=list)
    scompensazione: float = 0
    statistiche: dict[str, Any] = field(default_factory=dict)
    ciclo_in_corso: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.valore, int) or isinstance(self.valore, bool):
            raise ValueError("Il valore deve essere un numero intero.")
        if not (1 <= self.valore <= 90):
            raise ValueError(f"Numero non valido ({self.valore}): deve essere tra 1 e 90.")

    @property
    def decina(self) -> int:
        """Restituisce la decina (1 per 1-10, 2 per 11-20, ..., 9 per 81-90)."""
        return (self.valore - 1) // 10 + 1

    @property
    def occorrenze(self) -> int:
        """Numero totale di estrazioni in cui il numero è uscito."""
        return len(self.estrazioni)
    
    @property
    def ritardo_ultimo(self) -> int:
        """Ultimo ritardo registrato (0 se non ci sono ritardi)."""
        return self.ritardi_precedenti[-1] if self.ritardi_precedenti else 0

    @property
    def ritardo_massimo(self) -> int:
        """Ritardo massimo registrato (0 se non ci sono ritardi)."""
        return max(self.ritardi_precedenti) if self.ritardi_precedenti else 0
    
    # metodo poer aggiornare il ritardo
    def aggiorna_ritardo(self, index_estrazione: int) -> None:
        """Aggiorna il ritardo attuale basandosi sull'indice dell'estrazione corrente."""
        if self.ritardi_precedenti:
            self.ritardo_attuale = index_estrazione - self.estrazioni[-1]
        else:
            self.ritardo_attuale = index_estrazione

    def to_dict(self) -> dict[str, Any]:
        """Rappresentazione serializzabile sempre aggiornata."""
        return {
            "valore": self.valore,
            "decina": self.decina,
            "ritardi_precedenti": list(self.ritardi_precedenti),
            "ritardo_attuale": self.ritardo_attuale, 
            "ritardo_ultimo": self.ritardo_ultimo,
            "ritardo_massimo": self.ritardo_massimo,
            "occorrenze": self.occorrenze,
            # Se 'estrazioni' conterrà oggetti complessi (es. Estrazione),
            # potrai convertire ciascun elemento in stringa o dict qui.
            "estrazioni": list(self.estrazioni),
            "indici": list(self.indici),
            "uscite_numero": list(self.uscite_numero),
            "scompensazione": self.scompensazione,
            "statistiche": self.statistiche,
            "ciclo_in_corso": self.ciclo_in_corso,
            # TODO: inserire i valori k e le distribuzioni in un oggetto {}
            "probabilita": {
                "k_min": self.k_min,
                "k_max": self.k_max,
                "distribuzione_probabilita_empirica": self.distribuzione_probabilita_empirica,
                "distribuzione_probabilita_teorica": self.distribuzione_probabilita_reale,
                "distribuzione_differenze_probabilità": self.distribuzione_differenze,
                "distribuzione_differenze_uscite": self.distribuzione_differenze_uscite,
                "distribuzione_uscite": self.distribuzione_uscite,
                "distribuzione_possibile_uscita_successiva": self.distribuzione_successiva
            }
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)
        
# Estrazione
class Estrazione:
    def __init__(self, id: int, data: str, ruota: str, numeri: list[int]):
        self.id = id
        self.data = data
        self.ruota = ruota     # la ruota su cui è avvenuta l'estrazione
        self.nums = numeri     # lista di oggetti Numero
        # convertiamo i numeri in oggetti Numero
        self.Numeri = [Numero(n) if not isinstance(n, Numero) else n for n in self.nums]
        
# modello di archiviazione delle estrazioni
class ArchivioEstrazioni:
    def __init__(self, ruota: str, console: Console):
        self.ruota = ruota
        self._console = console
        
        # inizializiamo un archivio vuoto per le estrazioni della ruota specificata
        self.archivio = pd.DataFrame(columns=["data", "ruota", "1", "2", "3", "4", "5"])
        
    
    # metodo per importare le estrazioni dal web
    def importa_estrazioni_web(self):
        
        # aggiorniamo l'archivio delle estrazioni dal web
        update = Prompt.ask(
                "[bold green]Vuoi aggiornare l'archivio? (s/n):[/bold green] ", 
                console=self._console,
                default="n"
                ).lower()
        if update == 's':
            # scarichiamo l'archivio
            fn.update_archivio()
        else:
            self._console.print("Archivio non aggiornato.", style="bold red")   
            return
        
    # carichiamo la ruota
    def carica_ruota(self):
        self._console.print(f"Caricamento archivio per la ruota [bold yellow]{self.ruota}[/bold yellow]", style="bold green")
        
        try:
            file_path = f"{PATH_ESTR}/{self.ruota}.csv"
            self.archivio = pd.read_csv(file_path)
            self._console.print(f"Archivio per la ruota [bold yellow]{self.ruota}[/bold yellow] caricato con successo.", style="bold green")
            
            # printiamo una piccola anteprima dell'archivio
            self._console.print(f"\nAnteprima archivio per la ruota [bold yellow]{self.ruota}[/bold yellow]:", style="dim")
            self._console.print(self.archivio.head(), style="dim")
            
            # printiamo le dimensioni dell'archivio
            self._console.print(f"\nDimensioni archivio: {self.archivio.shape}", style="dim")
            
        except FileNotFoundError:
            self._console.print(f"Archivio per la ruota [bold yellow]{self.ruota}[/bold yellow] non trovato.", style="bold red")
            return

    # metodo per analizzare un numero specifico nella ruota
    def analizza_numero(self, numero: int) -> Numero:
        """Restituisce informazioni sul ritardo e sulle estrazioni di un numero specifico."""
        indici = [i for i, estrazione in enumerate(self.archivio.values) if numero in estrazione[2:]]
        # ad ogni indice aggiungiamo 1 per avere la posizione reale nell'archivio (1-based)
        estrazioni_numero = [i + 1 for i in indici]
        ritardo_attuale = 0
        if indici:
            # elenco dei ritardi tra le estrazioni del numero
            ritardi = []
            # aggiungiamo il primo ritardo come l'indice della prima estrazione per uniformità
            # se esce alla prima estrazione 0 mettiamo 0
            primo_ritardo = estrazioni_numero[0] - 1
            ritardi = [primo_ritardo] + [estrazioni_numero[i] - estrazioni_numero[i-1] for i in range(1, len(estrazioni_numero))]
            ritardo_attuale = len(self.archivio) - estrazioni_numero[-1]
            occorrenze = len(indici)
            ritardo_massimo = max(ritardi) if ritardi else 0
        else:
            occorrenze = 0
            ritardo_attuale = len(self.archivio)
            ritardo_massimo = 0
            ritardi = []
        return Numero(
            valore=numero,
            ritardi_precedenti=ritardi,
            indici=indici,
            estrazioni=estrazioni_numero,
            ritardo_attuale=ritardo_attuale
        )
        
    # metodo per analizzare la probabilità di uscita di un numero analizzando cicli da 90 estrazioni
    def probabilita_uscita(self, numero: int, limiti: tuple[float, float] = (0.125, 0.875)) -> dict:
        """Calcola la probabilità di uscita di un numero analizzando cicli da 90 estrazioni."""
        estrazioni = self.archivio
        numero_cicli = len(estrazioni) // 90
        
        # modello teorico di distribuzione delle uscite del numero 
        # in cicli da 90 estrazioni
        """ probabilita_cumulativa = 0
        k_min = 0
        k_max = 0
        for k in range(0, 16):
            probabilita_cumulativa += fn.prob_esatte_uscite(90, k)
            if probabilita_cumulativa >= limiti[0] and k_min == 0:
                k_min = k
            if probabilita_cumulativa >= limiti[1]:
                k_max = k
                break """
        
        # calcolo delle uscite del numero in ciascun ciclo da 90 estrazioni
        uscite_numero = []
        for ciclo in range(numero_cicli):
            # l'estrazione è un array dei valori delle ultime 5 colonne
            estrazioni_ciclo = estrazioni[ciclo*90:(ciclo+1)*90].values.flatten()
            uscite = sum(1 for estrazione in estrazioni_ciclo if numero == estrazione)
            uscite_numero.append(uscite)
            
        # calcoliamo la scompensazione, come differenza tra uscite per ogni ciclo
        # e la media teorica di uscite attese per ciclo (90 * 1/18)
        scompensazione = sum((uscite - 90 * (1/18)) for uscite in uscite_numero)
        
        # calcolo della distribuzione reale delle uscite del numero 
        # nei cicli da 90 estrazioni
        distribuzione_uscite = {}
        for uscite in uscite_numero:
            if uscite not in distribuzione_uscite:
                distribuzione_uscite[uscite] = 0
            distribuzione_uscite[uscite] += 1

        # ordiniamo la distribuzione delle uscite per chiave
        distribuzione_uscite = dict(sorted(distribuzione_uscite.items()))
        
        # determiniamo un dizionario dove dopo ogni numero di uscita ci dice quante volte è uscito nel ciclo successivo
        distribuzione_successiva = fn.conta_occorrenze_successive(uscite_numero)
        
        # calcolo della probabilità empirica cumulativa e determinazione dei limiti k_min e k_max
        probabilita_cumulativa = 0
        k_min = 0
        k_max = 0
        dizionario_probabilita_empirica = {}
        for k in range(0, 16):
            probabilità = fn.prob_empirica(k, distribuzione_uscite)
            dizionario_probabilita_empirica[k] = round(probabilità * 100, 2)
            
        for k in range(0, 16):
            probabilità = fn.prob_empirica(k, distribuzione_uscite)
            probabilita_cumulativa += round(probabilità * 100, 2)
            if probabilita_cumulativa < limiti[0]*100:
                k_min = k
            if probabilita_cumulativa > limiti[1]*100:
                k_max = k
                break
            
        # determiniamo la propabilità reale delle uscite 
        dizionario_probabilita_reale = {}
        for k in range(0, 16):
            probabilità = fn.prob_esatte_uscite(90, k)
            dizionario_probabilita_reale[k] = round(probabilità * 100, 2)
        
        # determiniamo per ogni chiave la differenza tra probabilità empirica e probabilità reale
        dizionario_differenze = {}
        for k in range(0, 16):
            differenza = dizionario_probabilita_empirica.get(k, 0) - dizionario_probabilita_reale.get(k, 0)
            dizionario_differenze[k] = round(differenza, 2)
            
        # calcoliamo la differenza in termini di uscite data dalla differenza tra probabilità empirica e probabilità reale
        # per 90 estrazioni per ciclo
        differenze_uscite = {}
        for k in range(0, 16):
            differenze_uscite[k] = round((dizionario_differenze.get(k, 0) * 90 / 100), 0)
        
        # determiniamo la media osservata delle uscite del numero
        cicli = numero_cicli - 1
        totale_uscite = 0
        media_osservata = 0
        for _ in range(cicli):
            uscite_nel_ciclo = uscite_numero[_]
            totale_uscite += uscite_nel_ciclo
        if cicli > 0:
            media_osservata = totale_uscite / cicli
            
        # dati relativi all'ultimo ciclo in corso
        inizio, fine = estrazioni.iloc[ciclo*90:(ciclo+1)*90].index[[0, -1]]
        data_inizio = estrazioni['Data'].iloc[fine]
        data_fine = estrazioni['Data'].iloc[-1]
        df_ciclo_in_corso = estrazioni.iloc[fine+1:]
        uscite_ciclo_in_corso = sum(1 for estrazione in df_ciclo_in_corso.values.flatten() if numero == estrazione)
        estrazioni_rimanenti = 90 - len(df_ciclo_in_corso)
        
        # individuiamo in che punto della distribuzione si trova
        posizione_distribuzione = None
        if uscite_ciclo_in_corso < k_min:
            posizione_distribuzione = f"<{limiti[0]*100:.1f}%"
        elif uscite_ciclo_in_corso > k_max:
            posizione_distribuzione = f">{limiti[1]*100:.1f}%"
        else:
            posizione_distribuzione = f"nel {((limiti[1]*100) - (limiti[0]*100)):.1f}% "
        
        media_attesa = 90 * (1/18)
        
        return {
            "k_min": k_min,
            "k_max": k_max,
            "distribuzione_probabilita_empirica": dizionario_probabilita_empirica,
            "distribuzione_probabilita_reale": dizionario_probabilita_reale,
            "distribuzione_differenze": dizionario_differenze,
            "distribuzione_differenze_uscite": differenze_uscite,
            "distribuzione_uscite": distribuzione_uscite,
            "distribuzione_successiva": distribuzione_successiva,
            "uscite_numero": uscite_numero,
            "scompensazione": scompensazione,
            "statistiche": {
                "cicli": cicli, 
                "media_attesa": media_attesa, 
                "media_osservata": round(media_osservata, 2)
            },
            "ciclo_in_corso": {
                "data_inizio": data_inizio,
                "data_fine": data_fine,
                "uscite": uscite_ciclo_in_corso,
                "estrazioni_rimanenti": estrazioni_rimanenti,
                "posizione_distribuzione": posizione_distribuzione,
                "scompensazione_prevista": (scompensazione + uscite_ciclo_in_corso - media_attesa)
            }
        }