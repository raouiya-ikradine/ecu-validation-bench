# Exigences de validation UDS (ECU moteur)

| ID | Exigence | Test |
|---|---|---|
| REQ-UDS-01 | L'ECU répond à ReadDataByIdentifier 0xF190 avec le VIN | test_lecture_vin |
| REQ-UDS-02 | Un DID inconnu renvoie le NRC 0x31 | test_did_inconnu_nrc_31 |
| REQ-UDS-03 | Un service inconnu renvoie le NRC 0x11 | test_service_inconnu_nrc_11 |
| REQ-UDS-04 | La lecture des DTC est refusée en session par défaut (NRC 0x7F) | test_dtc_refuses_en_session_par_defaut |
| REQ-UDS-05 | DiagnosticSessionControl 0x03 passe en session étendue | test_passage_en_session_etendue |
| REQ-UDS-06 | La lecture des DTC est acceptée en session étendue | test_dtc_acceptes_en_session_etendue |