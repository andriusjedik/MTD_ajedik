## Pagrindinis iejimo taskas vykdo visa analize nuo duomenu iki rezultatu
## Naudojimas: python paleisti.py

import pathlib
import pandas as pd

from duomenys.pakrovimas  import pakrauti_visus
from duomenys.apdorojimas import sujungti, apdoroti
from analize.palyginimas  import skaiciuoti_rqa_visiems, pilnas_palyginimas
from vizualizacija.grafikai import (
    rodyti_rekurentine_diagrama,
    rodyti_isgyvenamuma,
    rodyti_modeliu_palyginima,
    issaugoti,
)
from algoritmai.rqa import rekurentine_diagrama

_REZULTATAI = pathlib.Path(__file__).parent.parent / "rezultatai"
_REZULTATAI.mkdir(exist_ok=True)


def pagrindinis():
    # 1. Pakrovimas
    print("1. Pakraunami duomenys...")
    paxhr, mirtys = pakrauti_visus()
    print(f"   PAXHR: {paxhr['SEQN'].nunique():,} respondentai")
    print(f"   Mirusieji: {int(mirtys['MORTSTAT'].sum())}")

    # 2. Sujungimas ir požymiai
    print("2. Sujungiama ir skaičiuojami požymiai...")
    df_suj = sujungti(paxhr, mirtys)
    df_resp = apdoroti(df_suj)
    print(f"   Po filtravimo: {len(df_resp):,} respondentai")

    df_resp.to_csv(_REZULTATAI / "respondentai_pozymiai.csv", index=False)
    print(f"   Išsaugota: rezultatai/respondentai_pozymiai.csv")

    # 3. RQA rodikliai
    print("3. Skaičiuojami RQA rodikliai (gali užtrukti kelias minutes)...")
    rqa_df = skaiciuoti_rqa_visiems(df_suj)
    rqa_df.to_csv(_REZULTATAI / "rqa_rodikliai.csv", index=False)
    print(f"   Išsaugota: rezultatai/rqa_rodikliai.csv")

    # 4. Pavyzdinė rekurentinė diagrama (pirmas respondentas)
    print("4. Generuojama rekurentinė diagrama...")
    pirmas_seqn = df_suj["SEQN"].iloc[0]
    signalas = (
        df_suj[df_suj["SEQN"] == pirmas_seqn]["PAXAISMH"]
        .dropna().to_numpy(dtype=float)
    )
    rez = rekurentine_diagrama(signalas, D=3, d=24, proc=5.0)
    rodyti_rekurentine_diagrama(
        rez["REC"],
        issaugoti_kaip="rekurentine_diagrama_paxhr",
    )

    # 5. Kaplan-Meier kreivė
    print("5. Generuojama Kaplan-Meier kreivė...")
    df_km = df_resp.merge(rqa_df, on="SEQN", how="inner")
    rodyti_isgyvenamuma(
        df_km, grupavimo_kol="vmu_vidurkis",
        issaugoti_kaip="kaplan_meier_vmu",
    )

    # 6. Modelių palyginimas
    print("6. Lyginami modeliai...")
    rezultatai = pilnas_palyginimas(df_resp, rqa_df)
    print(rezultatai.to_string(index=False))
    rezultatai.to_csv(_REZULTATAI / "modeliu_palyginimas.csv", index=False)

    rodyti_modeliu_palyginima(
        rezultatai, issaugoti_kaip="modeliu_palyginimas"
    )

    print("\nVisa analizė baigta. Rezultatai:")
    print(f"  rezultatai/  – CSV lentelės")
    print(f"  figures/     – PDF paveikslai")


if __name__ == "__main__":
    pagrindinis()
