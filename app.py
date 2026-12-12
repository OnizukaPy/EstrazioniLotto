import Lib.Funtions as fn
from Models.Lottomatica import ArchivioEstrazioni, Numero
import Models.Ruote as Rt
from Lib.Path import PATH_ESTR

# importiamo le librerie di gestione della console con i colori e le barre di progresso
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn
from rich.theme import Theme
from rich.prompt import Prompt
from rich.text import Text

from pathlib import Path


# creiamo un oggetto di console per la gestione della stampa colorata
tema = Theme({
    "prompt.input": "bold green",
    "prompt.default": "dim italic cyan",
})
console = Console(theme=tema)

# creiamo un oggetto di archivio estrazioni
archivio = ArchivioEstrazioni(Rt.RUOTA_BARI, console)
archivio.importa_estrazioni_web()
archivio.carica_ruota()

# dichicariamo una lista di Numeri da 1 a 90
numeri = list(range(1, 91))
lista_numeri = []

# analizziamo ogni numero nella ruota
with Progress(
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
    BarColumn(),
    TaskProgressColumn(),
    console=console
) as progress:
    task = progress.add_task("Analizzando numeri...", total=len(numeri))
    for numero in numeri:
        # printiamo una linea di separazione per ogni numero analizzato
        console.print("-" * 60, style="dim")
        console.print(f"Analizzando il numero [bold cyan]{numero}[/bold cyan]", style="bold yellow")
        console.print(f"Recuperando informazioni per il numero {numero}...", style="dim")
        console.print("-" * 60, style="dim")
        
        numero_obj = archivio.analizza_numero(numero)
        lista_numeri.append(numero_obj)
        # stampiamo le informazioni del numero analizzato senza sovrascrivere la barra di progresso
        console.print(
            #f"[bold cyan]N.{numero_obj.valore:02d}[/bold cyan] | "
            f"Decina: [yellow]{numero_obj.decina}[/yellow] | "
            f"Occorrenze: [green]{numero_obj.occorrenze}[/green] | "
            f"Ritardo attuale: [magenta]{numero_obj.ritardo_attuale}[/magenta] | "
            f"Ritardo massimo: [red]{numero_obj.ritardo_massimo}[/red] "
        )
        
        probabilita = archivio.probabilita_uscita(numero)
        numero_obj.k_min = probabilita["k_min"]
        numero_obj.k_max = probabilita["k_max"]
        numero_obj.distribuzione_probabilita_empirica = probabilita["distribuzione_probabilita_empirica"]
        numero_obj.distribuzione_probabilita_reale = probabilita["distribuzione_probabilita_reale"]
        numero_obj.distribuzione_differenze = probabilita["distribuzione_differenze"]
        numero_obj.distribuzione_differenze_uscite = probabilita["distribuzione_differenze_uscite"]
        numero_obj.distribuzione_uscite = probabilita["distribuzione_uscite"]
        numero_obj.distribuzione_successiva = probabilita["distribuzione_successiva"]
        numero_obj.uscite_numero = probabilita["uscite_numero"]
        numero_obj.scompensazione = probabilita["scompensazione"]
        numero_obj.statistiche = probabilita["statistiche"]
        numero_obj.ciclo_in_corso = probabilita["ciclo_in_corso"]
        
        # printiamo un controllo che evidenzia come la lista delle uscite deve avere la stessa lunghezza della lista delle estrazioni
        if len(numero_obj.estrazioni) != len(numero_obj.ritardi_precedenti):
            console.print(f"[red]Errore: la lista delle uscite ha lunghezza {len(numero_obj.estrazioni)}, ma ci sono {len(numero_obj.ritardi_precedenti)} ritardi precedenti[/red]")
        
        
        # convertiamo le distribuzioni in formato JSON colorato per una visualizzazione più chiara
        dist_json = fn.formatta_coppie_tabulate(numero_obj.distribuzione_probabilita_empirica)
        
        # stampiamo le informazioni sulla probabilità di uscita del numero
        console.print(
            #f"[bold cyan]N.{numero_obj.valore:02d}[/bold cyan] | "
            f"k_min: [blue]{numero_obj.k_min}[/blue] | "
            f"k_max: [blue]{numero_obj.k_max}[/blue] | "
            f"Distribuzione probabilità empirica di uscite:\n{dist_json}"
        )
        
        # stampiamo la distribuzione della probabilità reale
        dist_prob_reale_json = fn.formatta_coppie_tabulate(numero_obj.distribuzione_probabilita_reale)
        console.print(
            f"Distribuzione probabilità teorica di uscita:\n{dist_prob_reale_json}"
        )

        # stampiamo la distribuzione delle differenze
        dist_diff_json = fn.formatta_coppie_tabulate(numero_obj.distribuzione_differenze)
        console.print(
            f"Distribuzione differenze tra le probabilità:\n{dist_diff_json}"
        )
        
        # stampiamo la distribuzione delle uscite
        dist_uscite_json = fn.formatta_coppie_tabulate(numero_obj.distribuzione_uscite)
        console.print(
            f"Distribuzione uscite:\n{dist_uscite_json}"
        )
        
        # stampiamo la distribuzione delle differenze di uscite
        dist_diff_uscite_json = fn.formatta_coppie_tabulate(numero_obj.distribuzione_differenze_uscite)
        console.print(
            f"Distribuzione differenze tra uscite empiriche e uscite teoriche:\n{dist_diff_uscite_json}"
        )
        
        # stampiamo la distribuzione successiva
        dist_successiva_json = fn.formatta_coppie_tabulate(numero_obj.distribuzione_successiva)
        console.print(
            f"Distribuzione successiva:\n{dist_successiva_json}"
        )
        
        # stampiamo le uscite per ciclo
        console.print(
            f"scompensazione: [red]{numero_obj.scompensazione}[/red] | "
            f"Uscite per ciclo: [green]{numero_obj.uscite_numero}[/green]"
        )
        
        # stampiamo le informazioni sulle statistiche del numero
        statistiche_colorate = fn.formatta_coppie_tabulate(numero_obj.statistiche)
        console.print(
            #f"[bold cyan]N.{numero_obj.valore:02d}[/bold cyan] | "
            f"Statistiche: \n{statistiche_colorate}"
        )
        
        # stampiamo le informazioni sul ciclo in corso del numero
        ciclo_colorato = fn.formatta_coppie_tabulate(numero_obj.ciclo_in_corso)
        console.print(
            #f"[bold cyan]N.{numero_obj.valore:02d}[/bold cyan] | "
            f"Ciclo in corso: \n{ciclo_colorato}"
        )
        
        progress.update(task, advance=1)
        
# salviamo un json con i dati dei numeri analizzati
import json
output_path = Path(PATH_ESTR) / "numeri_analizzati.json"
dati = [numero_obj.to_dict() for numero_obj in lista_numeri]
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(dati, f, indent=2, ensure_ascii=False)


