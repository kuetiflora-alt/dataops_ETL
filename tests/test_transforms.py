import pytest
import pandas as pd
from src.transform import clean, aggregate_by_month, aggregate_by_category


# ═══════════════════════════════════════════════════════════════════
#  Tests unitaires — clean()
# ═══════════════════════════════════════════════════════════════════

class TestClean:

    def test_clean_retire_email_vide(self, df_brut):
        """clean() doit supprimer les lignes sans email."""
        df = clean(df_brut)
        assert "" not in df["client_email"].values

    def test_clean_retire_montant_negatif(self, df_brut):
        """clean() doit supprimer les lignes avec montant <= 0."""
        df = clean(df_brut)
        assert (df["montant"] > 0).all()

    def test_clean_nombre_lignes(self, df_brut):
        """Apres clean(), 2 lignes valides restent (email vide + negatif supprimes)."""
        df = clean(df_brut)
        assert len(df) == 2

    def test_clean_email_lowercase(self, df_brut):
        """Les emails doivent etre en minuscules et sans espaces."""
        df = clean(df_brut)
        assert df["client_email"].iloc[0] == "alice@mail.com"

    def test_clean_montant_float(self, df_brut):
        """La colonne montant doit etre de type float64."""
        df = clean(df_brut)
        assert df["montant"].dtype == "float64"

    def test_clean_date_datetime(self, df_brut):
        """La colonne date_vente doit etre de type datetime."""
        df = clean(df_brut)
        assert pd.api.types.is_datetime64_any_dtype(df["date_vente"])

    def test_clean_ne_modifie_pas_original(self, df_brut):
        """clean() ne doit pas modifier le DataFrame original."""
        original_len = len(df_brut)
        clean(df_brut)
        assert len(df_brut) == original_len

    def test_clean_categorie_title_case(self, df_brut):
        """Les categories doivent etre en Title Case."""
        df = clean(df_brut)
        for val in df["categorie"]:
            assert val == val.title()

    def test_clean_reset_index(self, df_brut):
        """L'index doit etre reset apres clean()."""
        df = clean(df_brut)
        assert list(df.index) == list(range(len(df)))

    def test_clean_id_numeric(self, df_brut):
        """La colonne id doit etre numerique apres clean()."""
        df = clean(df_brut)
        assert pd.api.types.is_numeric_dtype(df["id"])


# ═══════════════════════════════════════════════════════════════════
#  Tests unitaires — aggregate_by_month()
# ═══════════════════════════════════════════════════════════════════

class TestAggregateByMonth:

    def test_agg_nombre_mois(self, df_clean):
        """Le DataFrame fixture a 2 mois distincts (janv + fevr)."""
        mart = aggregate_by_month(df_clean)
        assert len(mart) == 2

    def test_agg_ca_total(self, df_clean):
        """Le CA total doit correspondre a la somme des montants valides."""
        mart = aggregate_by_month(df_clean)
        assert mart["chiffre_affaires"].sum() == pytest.approx(320.5)

    def test_agg_colonnes_presentes(self, df_clean):
        """Le mart doit avoir les colonnes mois, chiffre_affaires, nb_transactions."""
        mart = aggregate_by_month(df_clean)
        assert set(mart.columns) >= {"mois", "chiffre_affaires", "nb_transactions"}

    def test_agg_ca_positifs(self, df_clean):
        """Tous les CA mensuels doivent etre positifs."""
        mart = aggregate_by_month(df_clean)
        assert (mart["chiffre_affaires"] > 0).all()

    def test_agg_tri_croissant(self, df_clean):
        """Le mart doit etre trie par mois croissant."""
        mart = aggregate_by_month(df_clean)
        mois_list = list(mart["mois"])
        assert mois_list == sorted(mois_list)

    def test_agg_nb_transactions_positif(self, df_clean):
        """nb_transactions doit etre positif pour chaque mois."""
        mart = aggregate_by_month(df_clean)
        assert (mart["nb_transactions"] > 0).all()

    def test_agg_full_3_mois(self, df_clean_full):
        """Sur le jeu complet (8 lignes valides), on doit avoir 3 mois."""
        mart = aggregate_by_month(df_clean_full)
        assert len(mart) == 3

    def test_agg_full_ca_total(self, df_clean_full):
        """CA total sur jeu complet = 1305.90 EUR (8 lignes valides)."""
        mart = aggregate_by_month(df_clean_full)
        assert mart["chiffre_affaires"].sum() == pytest.approx(1305.90)

    def test_agg_full_ca_janvier(self, df_clean_full):
        """CA janvier 2024 = 485.50 EUR."""
        mart = aggregate_by_month(df_clean_full)
        ca_jan = mart.loc[mart["mois"] == "2024-01", "chiffre_affaires"].values[0]
        assert ca_jan == pytest.approx(485.50)

    def test_agg_full_ca_fevrier(self, df_clean_full):
        """CA fevrier 2024 = 315.40 EUR."""
        mart = aggregate_by_month(df_clean_full)
        ca_fev = mart.loc[mart["mois"] == "2024-02", "chiffre_affaires"].values[0]
        assert ca_fev == pytest.approx(315.40)

    def test_agg_full_ca_mars(self, df_clean_full):
        """CA mars 2024 = 505.00 EUR."""
        mart = aggregate_by_month(df_clean_full)
        ca_mar = mart.loc[mart["mois"] == "2024-03", "chiffre_affaires"].values[0]
        assert ca_mar == pytest.approx(505.00)


# ═══════════════════════════════════════════════════════════════════
#  BONUS — Tests unitaires aggregate_by_category()
# ═══════════════════════════════════════════════════════════════════

class TestAggregateByCategory:

    def test_agg_cat_colonnes_presentes(self, df_clean_full):
        """Le mart doit avoir les colonnes categorie, chiffre_affaires, nb_transactions, montant_moyen."""
        mart = aggregate_by_category(df_clean_full)
        assert set(mart.columns) >= {
            "categorie", "chiffre_affaires", "nb_transactions", "montant_moyen"
        }

    def test_agg_cat_nombre_categories(self, df_clean_full):
        """Sur le jeu complet, 3 categories distinctes (Electronique, Maison, Vetements)."""
        mart = aggregate_by_category(df_clean_full)
        assert len(mart) == 3

    def test_agg_cat_ca_total_coherent(self, df_clean_full):
        """La somme des CA par categorie doit egaliser le CA total (1305.90 EUR)."""
        mart = aggregate_by_category(df_clean_full)
        assert mart["chiffre_affaires"].sum() == pytest.approx(1305.90)

    def test_agg_cat_electronique_premier(self, df_clean_full):
        """Electronique doit avoir le CA le plus eleve (tri descendant)."""
        mart = aggregate_by_category(df_clean_full)
        assert mart.iloc[0]["categorie"] == "Electronique"

    def test_agg_cat_montant_moyen_positif(self, df_clean_full):
        """Le montant moyen par categorie doit etre positif."""
        mart = aggregate_by_category(df_clean_full)
        assert (mart["montant_moyen"] > 0).all()

    def test_agg_cat_ne_modifie_pas_original(self, df_clean_full):
        """aggregate_by_category() ne doit pas modifier le DataFrame original."""
        original_len = len(df_clean_full)
        aggregate_by_category(df_clean_full)
        assert len(df_clean_full) == original_len
