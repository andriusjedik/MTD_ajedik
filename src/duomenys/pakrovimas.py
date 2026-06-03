import pathlib
import pandas as pd
import pyreadstat

_DUOM = pathlib.Path(__file__).parent.parent.parent / "data"

_PAXHR_H = _DUOM / "PAXHR_H.xpt"
_MORT_G  = _DUOM / "NHANES_2011_2012_MORT_2019_PUBLIC.dat"
_MORT_H  = _DUOM / "NHANES_2013_2014_MORT_2019_PUBLIC.dat"

# fixed-width column positions in the mortality file (0-indexed)
_MORT_COLSPECS = [(0,9),(14,15),(15,16),(16,19),(19,20),(20,21),(42,44),(45,47)]
_MORT_NAMES    = ["SEQN","ELIGSTAT","MORTSTAT","UCOD_LEADING",
                  "DIABETES","HYPERTEN","PERMTH_INT","PERMTH_EXM"]
_MORT_NA       = [".","..","   ","  "," ",""]


def pakrauti_paxhr() -> pd.DataFrame:
    df, _ = pyreadstat.read_xport(str(_PAXHR_H))
    df["CIKLAS"] = "H"
    return df


def pakrauti_mirtis() -> pd.DataFrame:
    def _skaityti(failas, ciklas):
        df = pd.read_fwf(str(failas), colspecs=_MORT_COLSPECS,
                         names=_MORT_NAMES, na_values=_MORT_NA)
        df["CIKLAS"] = ciklas
        return df

    return pd.concat([
        _skaityti(_MORT_G, "G"),
        _skaityti(_MORT_H, "H"),
    ], ignore_index=True)


def pakrauti_visus() -> tuple[pd.DataFrame, pd.DataFrame]:
    return pakrauti_paxhr(), pakrauti_mirtis()


if __name__ == "__main__":
    paxhr, mirtys = pakrauti_visus()
    print(f"PAXHR:  {len(paxhr):,} rows, {paxhr['SEQN'].nunique():,} respondents")
    print(f"deaths: {int(mirtys['MORTSTAT'].sum())}")
