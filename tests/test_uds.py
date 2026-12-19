import time
import uuid

import can
import isotp
import pytest

from uds.server import UdsServer


@pytest.fixture
def demander():
    """Démarre un serveur UDS neuf et renvoie une fonction d'envoi de requêtes."""
    canal = f"test_uds_{uuid.uuid4().hex[:8]}"
    bus_serveur = can.Bus(interface="virtual", channel=canal)
    bus_testeur = can.Bus(interface="virtual", channel=canal)

    serveur = UdsServer(bus_serveur)
    serveur.start()

    # Le testeur a les adresses inversées par rapport au serveur
    adresse = isotp.Address(isotp.AddressingMode.Normal_11bits, rxid=0x7E8, txid=0x7E0)
    testeur = isotp.CanStack(bus_testeur, address=adresse)

    def _demander(requete, attente=1.0):
        testeur.send(requete)
        debut = time.time()
        while time.time() - debut < attente:
            testeur.process()
            if testeur.available():
                return testeur.recv()
            time.sleep(0.001)
        return None

    yield _demander

    serveur.stop()
    bus_serveur.shutdown()
    bus_testeur.shutdown()


@pytest.mark.exigence("REQ-UDS-01")
def test_lecture_vin(demander):
    rep = demander(bytes([0x22, 0xF1, 0x90]))
    assert rep is not None, "aucune réponse"
    assert rep[:3] == bytes([0x62, 0xF1, 0x90])  # réponse positive 0x22 + 0x40
    assert len(rep) > 3  # le VIN suit l'identifiant


@pytest.mark.exigence("REQ-UDS-02")
def test_did_inconnu_nrc_31(demander):
    rep = demander(bytes([0x22, 0x12, 0x34]))
    assert rep == bytes([0x7F, 0x22, 0x31])  # requestOutOfRange


@pytest.mark.exigence("REQ-UDS-03")
def test_service_inconnu_nrc_11(demander):
    rep = demander(bytes([0x27, 0x01]))
    assert rep == bytes([0x7F, 0x27, 0x11])  # serviceNotSupported


@pytest.mark.exigence("REQ-UDS-04")
def test_dtc_refuses_en_session_par_defaut(demander):
    rep = demander(bytes([0x19, 0x02, 0xFF]))
    assert rep == bytes([0x7F, 0x19, 0x7F])  # serviceNotSupportedInActiveSession


@pytest.mark.exigence("REQ-UDS-05")
def test_passage_en_session_etendue(demander):
    rep = demander(bytes([0x10, 0x03]))
    assert rep is not None, "aucune réponse"
    assert rep[:2] == bytes([0x50, 0x03])  # réponse positive 0x10 + 0x40


@pytest.mark.exigence("REQ-UDS-06")
def test_dtc_acceptes_en_session_etendue(demander):
    assert demander(bytes([0x10, 0x03]))[:2] == bytes([0x50, 0x03])
    rep = demander(bytes([0x19, 0x02, 0xFF]))
    assert rep[:3] == bytes([0x59, 0x02, 0xFF])
    dtcs = rep[3:]
    assert len(dtcs) > 0 and len(dtcs) % 4 == 0  # 3 octets de code + 1 de statut