# ECU Validation Bench

![Tests UDS](https://github.com/raouiya-ikradine/ecu-validation-bench/actions/workflows/tests.yml/badge.svg)

Banque de validation virtuelle d'un réseau d'ECU (CAN / UDS).

Stack : Python, python-can, cantools, UDS (ISO 14229), ISO-TP, pytest, GitHub Actions

## Contenu

- Réseau CAN virtuel de 2 ECU (moteur, dashboard), messages décrits dans un fichier DBC
- Diagnostic UDS sur ISO-TP : sessions (0x10), lecture de DID (0x22), lecture de DTC (0x19)
- Tests pytest liés aux exigences (voir `docs/exigences.md`), rapport HTML
- Intégration continue avec GitHub Actions

## Lancer les tests

    python -m pytest -v --html=reports/rapport_tests.html --self-contained-html
## Statut

Fonctionnel : réseau CAN, UDS, tests pytest, intégration continue, injection de défauts.

- Injection de défauts : ECU muet, valeur hors plage, retard de réponse UDS
- Injection de défauts : ECU muet, valeur hors plage, retard de réponse UDS