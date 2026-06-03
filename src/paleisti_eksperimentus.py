## Paleidzia tris RQA parametru eksperimentus su 5-fold kryzmine validacija
## Naudojimas (is src/ katalogo): python paleisti_eksperimentus.py

import pathlib
import sys
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))

from duomenys.pakrovimas  import pakrauti_visus
from duomenys.apdorojimas import sujungti, apdoroti
from analize.eksperimentai import paleisti
from vizualizacija.papildomi_grafikai import eksperimentu_palyginimas

_REZULTATAI = pathlib.Path(__file__).parent.parent / "rezultatai"
_REZULTATAI.mkdir(exist_ok=True)


def pagrindinis():
    print("1. Pakraunami duomenys...")
    paxhr, mirtys = pakrauti_visus()
    df_suj  = sujungti(paxhr, mirtys)
    df_resp = apdoroti(df_suj)
    print(f"   n = {len(df_resp):,} respondentai")

    print("2. Vykdomi eksperimentai (E1, E2, E3), kiekvienas n=2000 subsample...")
    eks_df = paleisti(df_suj, df_resp)
    eks_df.to_csv(_REZULTATAI / "eksperimentai.csv", index=False)
    print("\nRezultatai:")
    print(eks_df.to_string(index=False))

    print("\n3. Generuojama diagrama...")
    eksperimentu_palyginimas(eks_df)

    print("\nBaigta. Išsaugota:")
    print("  rezultatai/eksperimentai.csv")
    print("  figures/eksperimentu_palyginimas.pdf")


if __name__ == "__main__":
    pagrindinis()
