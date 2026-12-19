"""Injection de défaut : un bus CAN virtuel dont l'envoi est retardé (ECU qui répond trop tard)."""
import time

from can.interfaces.virtual import VirtualBus


class BusLent(VirtualBus):
    """Bus virtuel qui attend `delai` secondes avant chaque envoi de trame."""

    def __init__(self, channel, delai, **kwargs):
        super().__init__(channel=channel, **kwargs)
        self.delai = delai
        self.ferme = False

    def send(self, msg, timeout=None):
        time.sleep(self.delai)
        if self.ferme:  # le bus a été fermé pendant le retard : on n'envoie plus rien
            return
        super().send(msg, timeout)

    def shutdown(self):
        self.ferme = True
        super().shutdown()