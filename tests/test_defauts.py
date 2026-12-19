"""Injection de défauts : ECU muet, valeur hors plage, retard de réponse UDS."""
import time
import uuid

import can
import isotp
import pytest

from ecus.dashboard_ecu import DashboardEcu
from ecus.engine_ecu import EngineEcu
from faults.bus_lent import BusLent
from uds.server import UdsServer


def attendre(condition, delai=3.0):
    """Attend qu'une condition devienne vraie (renvoie True) ou que le délai expire."""
    fin = time.time() + delai
    while time.time() < fin:
        if condition():
            return True
        time.sleep(0.01)
    return False


@pytest.fixture
def reseau():
    """Réseau CAN virtuel : ECU moteur + dashboard, sur un canal unique."""
    canal = f"defauts_{uuid.uuid4().hex[:8]}"
    bus_moteur = can.Bus(interface="virtual", channel=canal)
    bus_dashboard = can.Bus(interface="virtual", channel=canal)

    moteur = EngineEcu(bus_moteur, period=0.05)
    dashboard = DashboardEcu(bus_dashboard, timeout=0.3, verbose=False)
    moteur.start()
    dashboard.start()

    yield moteur, dashboard

    moteur.stop()
    dashboard.stop()
    bus_moteur.shutdown()
    bus_dashboard.shutdown()


@pytest.mark.exigence("REQ-FLT-01")
def test_ecu_muet_detecte(reseau):
    moteur, dashboard = reseau
    assert attendre(lambda: dashboard.engine_alive), "le moteur n'a jamais été détecté"

    moteur.stop()  # défaut : l'ECU moteur n'émet plus

    assert attendre(lambda: not dashboard.engine_alive), "le silence n'a pas été détecté"


@pytest.mark.exigence("REQ-FLT-02")
def test_valeur_hors_plage_rejetee(reseau):
    moteur, dashboard = reseau
    assert attendre(lambda: dashboard.last_values is not None), "aucune valeur valide reçue"

    moteur.overrides = {"EngineSpeed": 9000}  # défaut : plus que le maximum du DBC (8000)

    assert attendre(lambda: dashboard.rejected_frames > 0), "la valeur hors plage n'a pas été rejetée"
    assert dashboard.last_values["EngineSpeed"] <= 8000  # la valeur invalide n'est jamais retenue


@pytest.fixture
def uds_avec_retard():
    """Serveur UDS dont les réponses partent avec un retard réglable."""
    ressources = []

    def _creer(delai_serveur):
        canal = f"retard_{uuid.uuid4().hex[:8]}"
        bus_serveur = BusLent(canal, delai_serveur)
        bus_testeur = can.Bus(interface="virtual", channel=canal)
        serveur = UdsServer(bus_serveur)
        serveur.start()
        adresse = isotp.Address(isotp.AddressingMode.Normal_11bits, rxid=0x7E8, txid=0x7E0)
        testeur = isotp.CanStack(bus_testeur, address=adresse)
        ressources.append((serveur, bus_serveur, bus_testeur))

        def demander(requete, attente):
            testeur.send(requete)
            debut = time.time()
            while time.time() - debut < attente:
                testeur.process()
                if testeur.available():
                    return testeur.recv()
                time.sleep(0.001)
            return None

        return demander

    yield _creer

    for serveur, bus_serveur, bus_testeur in ressources:
        serveur.stop()
        if hasattr(serveur, "join"):
            serveur.join(timeout=2)  # attendre l'arrêt du serveur avant de fermer les bus
        bus_serveur.shutdown()
        bus_testeur.shutdown()


@pytest.mark.exigence("REQ-FLT-03")
def test_retard_de_reponse_declenche_timeout(uds_avec_retard):
    demander = uds_avec_retard(delai_serveur=0.5)  # défaut : l'ECU répond après 500 ms
    rep = demander(bytes([0x10, 0x03]), attente=0.2)  # le testeur n'attend que 200 ms
    assert rep is None  # timeout détecté côté testeur


@pytest.mark.exigence("REQ-FLT-03")
def test_reponse_lente_mais_dans_le_delai(uds_avec_retard):
    demander = uds_avec_retard(delai_serveur=0.3)
    debut = time.perf_counter()
    rep = demander(bytes([0x10, 0x03]), attente=1.5)
    duree = time.perf_counter() - debut
    assert rep is not None and rep[:2] == bytes([0x50, 0x03])
    assert duree >= 0.3  # la réponse est bien arrivée avec le retard injecté