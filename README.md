# Rekurentinės kvantifikacijos analizė ir išgyvenamumo prognozavimas

Magistro darbas — Vilniaus universitetas, Kompiuterinio ir duomenų modeliavimo katedra.

## Apie darbą

Rekurentinės kvantifikacijos analizė (RQA) taikoma NHANES PAXHR valandinių akselerometrijos duomenų (2013–2014) dinamikos charakterizavimui ir mirtingumo prognozavimui naudojant Cox proporcingų rizikų modelį.

## Struktūra

```
darbas/
├── doc/          # LaTeX šaltinis (kompiliuoti su XeLaTeX)
├── figures/      # sugeneruoti paveikslai (PDF)
├── rezultatai/   # skaičiavimų rezultatai (CSV)
├── src/          # Python kodas
│   ├── algoritmai/     # RQA ir išgyvenamumo modeliai
│   ├── analize/        # palyginimas ir eksperimentai
│   ├── duomenys/       # pakrovimas ir apdorojimas
│   └── vizualizacija/  # grafikų generavimas
└── data/         # duomenys (PAXHR_H.xpt atsisiųsti atskirai)
```

## Duomenys

`data/PAXHR_H.xpt` (138 MB) į repozitoriją neįkeltas — atsisiųsti iš [NHANES](https://wwwn.cdc.gov/nchs/nhanes/search/datapage.aspx?Component=Examination&CycleBeginYear=2013).

Mirties duomenys (`NHANES_2013_2014_MORT_2019_PUBLIC.dat`, `NHANES_2011_2012_MORT_2019_PUBLIC.dat`) — iš [CDC Linked Mortality Files](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm).

## Paleidimas

```bash
cd src
pip install -r reikalavimai.txt
python paleisti.py
```

## Kompiliavimas (XeLaTeX)

```bash
cd doc
xelatex mainDocument_LT.tex
bibtex mainDocument_LT
xelatex mainDocument_LT.tex
xelatex mainDocument_LT.tex
```
