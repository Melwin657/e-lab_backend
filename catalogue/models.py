import uuid

from django.conf import settings
from django.db import models


class Reactif(models.Model):
    class Etat(models.TextChoices):
        SOLIDE = "solide", "Solide"
        LIQUIDE = "liquide", "Liquide"
        GAZ = "gaz", "Gaz"
        SOLUTION = "solution", "Solution"

    class Danger(models.TextChoices):
        AUCUN = "aucun", "Aucun"
        FAIBLE = "faible", "Faible"
        MOYEN = "moyen", "Moyen"
        ELEVE = "eleve", "Élevé"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100)
    formule = models.CharField(max_length=50, blank=True)
    etat = models.CharField(max_length=20, choices=Etat.choices, default=Etat.SOLIDE)
    couleur = models.CharField(max_length=20, blank=True)
    danger = models.CharField(max_length=20, choices=Danger.choices, default=Danger.AUCUN)
    fiche_securite = models.TextField(blank=True)

    def __str__(self):
        return f"{self.nom} ({self.formule})" if self.formule else self.nom


class Materiel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100)
    capacite_ml = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.nom


class Experience(models.Model):
    class Difficulte(models.TextChoices):
        FACILE = "facile", "Facile"
        MOYEN = "moyen", "Moyen"
        DIFFICILE = "difficile", "Difficile"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    titre = models.CharField(max_length=200)
    objectif = models.TextField()
    description = models.TextField(blank=True)
    niveau = models.CharField(max_length=50)
    chapitre = models.CharField(max_length=100, blank=True)
    difficulte = models.CharField(
        max_length=20, choices=Difficulte.choices, default=Difficulte.FACILE
    )
    materiels = models.ManyToManyField(Materiel, blank=True, related_name="experiences")
    reactifs = models.ManyToManyField(Reactif, blank=True, related_name="experiences")
    regles = models.JSONField(default=dict, blank=True)
    publiee = models.BooleanField(default=False)
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="experiences_creees",
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titre