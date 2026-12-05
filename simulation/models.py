import uuid

from django.conf import settings
from django.db import models


class Tentative(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    eleve = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tentatives"
    )
    experience = models.ForeignKey(
        "catalogue.Experience", on_delete=models.CASCADE, related_name="tentatives"
    )
    participation = models.ForeignKey(
        "travaux.Participation",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="tentatives",
    )
    debut = models.DateTimeField(auto_now_add=True)
    fin = models.DateTimeField(null=True, blank=True)
    journal_actions = models.JSONField(default=list, blank=True)
    resultat = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.eleve} - {self.experience} ({self.debut:%d/%m/%Y %H:%M})"