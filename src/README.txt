Kaip paleisti
=============

1. Reikalavimai
   Python 3.10 ar naujesnė versija.
   Įdiegti priklausomybes:
       pip install -r reikalavimai.txt

2. Duomenų paruošimas
   Duomenys yra viešai prieinami ir turi būti atsisiųsti atskirai.
   Sukurkite aplanką ../data/ (šalia src/) ir įdėkite šiuos failus:

   a) NHANES 2011-2012 akselerometro duomenys (PAXHR_G.xpt, ~122 MB):
      https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/PAXHR_G.xpt
      Įdėti į: data/reccurent/PAXHR_G.xpt

   b) NHANES 2013-2014 akselerometro duomenys (PAXHR_H.xpt, ~138 MB):
      https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/PAXHR_H.xpt
      Įdėti į: data/PAXHR_H.xpt

   c) Mirčių duomenys 2011-2012 (~464 KB):
      https://ftp.cdc.gov/pub/health_statistics/nchs/datalinkage/linked_mortality/NHANES_2011_2012_MORT_2019_PUBLIC.dat
      Įdėti į: data/NHANES_2011_2012_MORT_2019_PUBLIC.dat

   d) Mirčių duomenys 2013-2014 (~483 KB):
      https://ftp.cdc.gov/pub/health_statistics/nchs/datalinkage/linked_mortality/NHANES_2013_2014_MORT_2019_PUBLIC.dat
      Įdėti į: data/NHANES_2013_2014_MORT_2019_PUBLIC.dat

3. Paleisti visą analizę
   Iš src/ aplanko:
       python paleisti.py

   Rezultatai išsaugomi:
       ../rezultatai/  – lentelės CSV formatu
       ../figures/     – paveikslai PDF formatu (vektorinė grafika)

4. Moduliai (gali būti vykdomi atskirai testavimui)
       python -m duomenys.pakrovimas      – patikrina duomenų pakrovimą
       python -m algoritmai.rqa           – RQA testavimas sintetiniu signalu
       python -m algoritmai.isgyvenamumas – modelių testavimas sintetiniais duomenimis
