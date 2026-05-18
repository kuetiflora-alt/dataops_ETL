import pytest
import pandas as pd
import psycopg2
import os
from sqlalchemy import create_engine

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://etl_user:etl_secret@localhost:5432/warehouse"
)

# ── Fixtures pandas (SANS base de donnees) ────────────────────────────────────

@pytest.fixture
def df_brut():
    """DataFrame brut avec lignes invalides intentionnelles."""
    return pd.DataFrame({
        "id":           ["1",           "2",           "3",            "4"],
        "client_email": ["Alice@Mail.com", "",          "bob@mail.com", "carol@mail.com"],
        "date_vente":   ["2024-01-05",  "2024-01-06",  "2024-01-07",   "2024-02-01"],
        "montant":      ["120.5",       "50",          "-10",          "200"],
        "categorie":    ["electronique","vetements",   "maison",       "electronique"],
    })


@pytest.fixture
def df_clean(df_brut):
    """DataFrame apres clean() — reutilisable dans tous les tests."""
    from src.transform import clean
    return clean(df_brut)


@pytest.fixture
def df_brut_full():
    """DataFrame complet (10 lignes) issu du fichier ventes.csv."""
    return pd.DataFrame({
        "id":           ["1","2","3","4","5","6","7","8","9","10"],
        "client_email": ["alice@mail.com","bob@mail.com","alice@mail.com",
                         "carol@mail.com","bob@mail.com","dave@mail.com",
                         "","carol@mail.com","alice@mail.com","eve@mail.com"],
        "date_vente":   ["2024-01-05","2024-01-12","2024-01-18",
                         "2024-02-03","2024-02-14","2024-02-20",
                         "2024-03-01","2024-03-08","2024-03-15","2024-03-22"],
        "montant":      ["120.50","45.00","320.00","89.90","210.00",
                         "15.50","60.00","430.00","75.00","-10.00"],
        "categorie":    ["Electronique","Vetements","Electronique","Maison",
                         "Electronique","Vetements","Maison","Electronique",
                         "Maison","Vetements"],
    })


@pytest.fixture
def df_clean_full(df_brut_full):
    """DataFrame complet apres clean() — 8 lignes valides."""
    from src.transform import clean
    return clean(df_brut_full)


# ── Fixtures PostgreSQL (tests d'integration uniquement) ─────────────────────

@pytest.fixture(scope="session")
def db():
    conn = psycopg2.connect(DATABASE_URL)
    yield conn
    conn.close()


@pytest.fixture(scope="session")
def engine():
    return create_engine(DATABASE_URL)
