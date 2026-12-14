# README
Script för loggning/validering/monitorering av energimätare.

## Installation
```
    (.venv) $ pip install -r Requirements.txt
```

## Använd
`modbus_client.py` - läser mätaren och skriver log till fil. Felhantering: Logg.

`main.py` - kör lokal webserver som visar mätvärden i realtid. Felhantering: -10 indikerar invalid mätning:

![Mätvärden](screenshot.png)

## Protokoll

* Register: input 30001-3051, läs med funktion 0x4
* Format: uint32, swapped, little-endian
* Unit ID: 200
* Interval: 5 sec 

| Namn            | Register | Offset | Enhet | Skalfaktor  |
|-----------------|----------|--------|-------|-------------|
|     I1          | 30001    | 0      | A     | 10          |
|     I2          | 30003    | 2      | A     | 10          |
|     I3          | 30005    | 4      | A     | 10          |
|     Power OUT - | 30015    | 14     | kW    | 1000        |
|     Power IN +  | 30023    | 22     | kW    | 1000        |
|     Reac OUT -  | 30031    | 30     | kVAr  | 1000        |
|     Reac IN +   | 30039    | 38     | kVAr  | 1000        |
|     V1          | 30047    | 46     | V     | 10          |
|     V2          | 30049    | 48     | V     | 10          |
|     V3          | 30051    | 50     | V     | 10          |

## Analys

Använd `collate.py` för att konvertera mellan olika tidsintervall.