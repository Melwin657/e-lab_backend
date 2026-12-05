import uuid

from django.conf import settings
from django.db import models


class Classe(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100)
    niveau = models.CharField(max_length=50)
    annee_scolaire = models.CharField(max_length=20, blank=True)
    etablissement = models.ForeignKey(
        "accounts.Etablissement",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="classes",
    )
    professeur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="classes_enseignees",
    )
    eleves = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="classes_suivies"
    )

    def __str__(self):
        return f"{self.nom} ({self.niveau})"