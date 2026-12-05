import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class Etablissement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=200)
    ville = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.nom


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ELEVE = "eleve", "Élève"
        PROFESSEUR = "professeur", "Professeur"
        ADMIN = "admin", "Administrateur"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ELEVE)
    matricule = models.CharField(max_length=50, blank=True)
    etablissement = models.ForeignKey(
        Etablissement,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="utilisateurs",
    )
    est_valide = models.BooleanField(default=True)