# MeshLiscia — corpi solidi lisci da mesh STL in Autodesk Fusion

**Un clic: da mesh STL / OBJ / 3MF a corpo solido B-Rep pulito e liscio**, fatto di veri piani, cilindri, coni e tori, senza più migliaia di triangoli.

🇬🇧 [English version](README.md)

![Prima e dopo](docs/before-after.png)

## Perché

La *Converti mesh* standard di Fusion (sfaccettata) trasforma ogni triangolo in una faccia. Il risultato è pesante e difficile da modificare. Il metodo *Prismatico* dà facce pulite, ma funziona solo dopo aver generato a mano i gruppi di facce, e senza quel passaggio fallisce con `MESH_FAILED_BREP`.

MeshLiscia fa tutta la sequenza al posto tuo, nella cronologia, con un pulsante:

1. **Genera gruppi di facce**, metodo *Accurato* (riconosce le forme geometriche)
2. **Converti mesh**, metodo *Prismatico* → piani, cilindri, coni, tori
3. Nasconde la mesh originale e mostra un riepilogo (facce, solido sì/no, volume)

### Risultato reale (pezzo nell'immagine)

| | Conversione sfaccettata | MeshLiscia |
|---|---|---|
| Facce | 4.332 triangoli | 237 (133 piani, 71 cilindri, 21 tori, 12 coni) |
| Misure | 102,5 × 45,8 × 158,5 mm | 102,5 × 45,8 × 158,5 mm (identiche) |

Su un secondo pezzo (il coperchio) il volume è passato da 58,422 cm³ (mesh) a 58,437 cm³ (solido): lo 0,03% di differenza.

## Comandi

| Pulsante | Dove | Cosa fa |
|---|---|---|
| **Mesh → Solido liscio** | *Mesh → Modifica* e *Solido → Modifica* | Converte le mesh selezionate (una o più) |
| **Importa mesh liscia** | *Mesh → Crea* | Importa uno o più file STL/OBJ/3MF (in mm) e li converte subito |

## Installazione

1. Scarica il repository (**Code → Download ZIP**) oppure lo ZIP da **Releases**.
2. Copia la cartella `MeshLiscia` nella cartella degli add-in:
   - Windows: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`
   - macOS: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/`
3. In Fusion premi **Shift+S**, cerca **MeshLiscia**, accendi l'interruttore **Esegui** e spunta **Esecuzione all'avvio**.

## Requisiti e limiti

> **⚠️ Serve la licenza giusta: la conversione mesh *Prismatica* NON è disponibile in *Fusion per uso personale* (licenza gratuita/hobbistica).**
> Funziona con un abbonamento Fusion a pagamento, con la licenza Education o con quella Startup.
> Con la licenza per uso personale l'add-in si ferma al passaggio di conversione e mostra
> `Non convertite: … No rights for mesh conversion`. È un limite della licenza di Fusion, non un errore: nessun add-in può aggirarlo.
> Verifica veloce: *Mesh → Modifica → Converti mesh* → se nel menu *Metodo* **Prismatico** è grigio, MeshLiscia non funzionerà.

- Il progetto deve essere **parametrico** (cronologia attiva). Se non lo è, l'add-in avvisa.
- Rende al meglio su **pezzi meccanici / prismatici**: scatole, staffe, coperchi, contenitori, pezzi stampati in 3D.
- Con mesh organiche (volti, figure, scansioni di sculture) la conversione prismatica può fallire. Il riepilogo indica quale mesh non è stata convertita.
- I file importati vengono letti in **millimetri**.
- Provato su Windows con Fusion (versione di dicembre 2026), licenza Education. Sono benvenute segnalazioni da chi usa macOS.

## Problemi

L'add-in scrive un registro, `MeshLiscia_log.txt`, accanto a `MeshLiscia.py`. Contiene l'avvio, i pannelli trovati, ogni conversione e ogni errore completo. Allegalo quando apri una segnalazione (Issue).

## Licenza

MIT: libero per uso personale e commerciale.
