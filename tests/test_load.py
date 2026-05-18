import pytest
from src.load import create_tables, load_ventes, load_mart, load_mart_category
from src.transform import aggregate_by_month, aggregate_by_category


@pytest.fixture(scope="module", autouse=True)
def setup_db(db, engine, df_clean_full):
    """Prepare la base : cree les tables et charge les donnees de test."""
    create_tables(db)
    load_ventes(df_clean_full, engine)
    load_mart(aggregate_by_month(df_clean_full), engine)
    load_mart_category(aggregate_by_category(df_clean_full), engine)


def query(db, sql):
    with db.cursor() as cur:
        cur.execute(sql)
        return cur.fetchone()[0]


# ═══════════════════════════════════════════════════════════════════
#  Tests integration — table ventes_propres
# ═══════════════════════════════════════════════════════════════════

class TestLoadVentes:

    def test_ventes_propres_count(self, db, df_clean_full):
        """La table doit contenir le meme nombre de lignes que le DataFrame (8)."""
        n = query(db, "SELECT COUNT(*) FROM ventes_propres")
        assert n == len(df_clean_full)

    def test_ventes_pas_de_montant_negatif(self, db):
        """Aucun montant negatif dans la table."""
        n = query(db, "SELECT COUNT(*) FROM ventes_propres WHERE montant <= 0")
        assert n == 0

    def test_ventes_pas_email_vide(self, db):
        """Aucun email vide dans la table."""
        n = query(db, """
            SELECT COUNT(*) FROM ventes_propres
            WHERE client_email IS NULL OR client_email = ''
        """)
        assert n == 0

    def test_ventes_ca_total(self, db):
        """CA total dans la table = 1305.90 EUR."""
        total = query(db, "SELECT SUM(montant) FROM ventes_propres")
        assert float(total) == pytest.approx(1305.90)

    def test_ventes_colonnes_non_nulles(self, db):
        """Aucune ligne avec id NULL."""
        n = query(db, "SELECT COUNT(*) FROM ventes_propres WHERE id IS NULL")
        assert n == 0


# ═══════════════════════════════════════════════════════════════════
#  Tests integration — table ca_par_mois
# ═══════════════════════════════════════════════════════════════════

class TestLoadMart:

    def test_ca_par_mois_count(self, db):
        """La table ca_par_mois doit contenir 3 mois."""
        n = query(db, "SELECT COUNT(*) FROM ca_par_mois")
        assert n == 3

    def test_ca_par_mois_ca_positif(self, db):
        """Tous les CA mensuels doivent etre positifs."""
        mini = query(db, "SELECT MIN(chiffre_affaires) FROM ca_par_mois")
        assert mini > 0

    def test_ca_par_mois_ca_total(self, db):
        """La somme des CA mensuels = 1305.90 EUR."""
        total = query(db, "SELECT SUM(chiffre_affaires) FROM ca_par_mois")
        assert float(total) == pytest.approx(1305.90)

    def test_ca_par_mois_nb_transactions(self, db):
        """La somme des transactions = 8 (total lignes valides)."""
        total = query(db, "SELECT SUM(nb_transactions) FROM ca_par_mois")
        assert total == 8


# ═══════════════════════════════════════════════════════════════════
#  BONUS — Tests integration table ca_par_categorie
# ═══════════════════════════════════════════════════════════════════

class TestLoadMartCategory:

    def test_ca_par_categorie_count(self, db):
        """La table ca_par_categorie doit contenir 3 categories."""
        n = query(db, "SELECT COUNT(*) FROM ca_par_categorie")
        assert n == 3

    def test_ca_par_categorie_ca_positif(self, db):
        """Tous les CA par categorie doivent etre positifs."""
        mini = query(db, "SELECT MIN(chiffre_affaires) FROM ca_par_categorie")
        assert mini > 0

    def test_ca_par_categorie_total_coherent(self, db):
        """La somme des CA par categorie = 1305.90 EUR."""
        total = query(db, "SELECT SUM(chiffre_affaires) FROM ca_par_categorie")
        assert float(total) == pytest.approx(1305.90)


# ═══════════════════════════════════════════════════════════════════
#  Tests integration — run_log
# ═══════════════════════════════════════════════════════════════════

class TestRunLog:

    def test_run_log_table_exists(self, db):
        """La table run_log doit exister."""
        n = query(db, """
            SELECT COUNT(*) FROM information_schema.tables
            WHERE table_name = 'run_log'
        """)
        assert n == 1
