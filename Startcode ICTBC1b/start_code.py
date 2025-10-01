# import modulen
from pathlib import Path
import json
import pprint
from database_wrapper import Database


# initialisatie

# parameters voor connectie met de database
db = Database(host="localhost", gebruiker="user", wachtwoord="password", database="attractiepark")


# main

# Haal de eigenschappen op van een personeelslid
# altijd verbinding openen om query's uit te voeren
db.connect()

# pas deze query aan om het juiste personeelslid te selecteren
select_query = "SELECT * FROM personeelslid WHERE id = 4"
personeelslid = db.execute_query(select_query)

# altijd verbinding sluiten met de database als je klaar bent
db.close()

pprint.pp(personeelslid) # print de resultaten van de query op een overzichtelijke manier
print(personeelslid[0]['naam']) # voorbeeld van hoe je bij een eigenschap komt



# Haal alle onderhoudstaken op
# altijd verbinding openen om query's uit te voeren
db.connect()

# pas deze query aan en voeg queries toe om de juiste onderhoudstaken op te halen


select_query = f"""
SELECT * FROM onderhoudstaak
WHERE beroepstype = '{personeelslid[0]['beroepstype']}'
AND bevoegdheid = '{personeelslid[0]['bevoegdheid']}'
AND afgerond = 0"""

onderhoudstaken = db.execute_query(select_query)

# altijd verbinding sluiten met de database als je klaar bent
db.close()

# pprint.pp(onderhoudstaken) # print de resultaten van de query op een overzichtelijke manier

# Max fysieke belasting van het personeelslid
max_fysieke_belasting = personeelslid[0]['verlaagde_fysieke_belasting']

# Filter taken die de fysieke belasting overschrijden
geschikte_taken = [
    taak for taak in onderhoudstaken
    if taak["fysieke_belasting"] <= max_fysieke_belasting
]

#Bereken totale duur van dagtaken

totale_duur = sum([taak["duur"] for taak in onderhoudstaken])

# verzamel alle benodigde gegevens in een dictionary
dagtakenlijst = {
    "personeelsgegevens" : {
        "naam": personeelslid[0]['naam'], # voorbeeld van hoe je bij een eigenschap komt
        "werktijd": personeelslid[0]['werktijd'],
        "beroepstype": personeelslid[0]['beroepstype'],
        "bevoegdheid": personeelslid[0]['bevoegdheid'],
        "specialismen": personeelslid[0]['specialist_in_attracties'].split(",") if personeelslid[0]['specialist_in_attracties'] else [],
        "pauze_opsplitsen": bool(personeelslid[0]['pauze_opsplitsen']),
        "leeftijd": personeelslid[0]['leeftijd'],
        "max_fysieke_belasting": personeelslid[0]['verlaagde_fysieke_belasting']
    },
    "weergegevens" : {
        # STAP 4: vul aan met weergegevens
    }, 
    "dagtaken": [
        {
        "id": taak["id"],
        "omschrijving": taak["omschrijving"],
        "duur": taak["duur"],
        "attractie": taak["attractie"],
        "prioriteit": taak["prioriteit"],
        "fysieke_belasting": taak["fysieke_belasting"],
        "beroepstype": taak.get("beroepstype", personeelslid[0]['beroepstype']),
        "bevoegdheid": taak.get("bevoegdheid", personeelslid[0]['bevoegdheid']),
        "is_buitenwerk": taak.get("is_buitenwerk", 0)
        }
        for taak in geschikte_taken
    ] # STAP 2: hier komt een lijst met alle dagtaken
    ,
    "totale_duur": totale_duur # STAP 3: aanpassen naar daadwerkelijke totale duur
}

# uiteindelijk schrijven we de dictionary weg naar een JSON-bestand, die kan worden ingelezen door de acceptatieomgeving
output_map = Path("json_output")

bestandsnaam = output_map / f"dagtakenlijst_{personeelslid[0]['id']}.json"
with open(bestandsnaam, 'w', encoding="utf-8") as json_bestand_uitvoer:
    json.dump(dagtakenlijst, json_bestand_uitvoer, indent=4, ensure_ascii=False)