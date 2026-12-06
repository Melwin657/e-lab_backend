import secrets
import uuid
from django.core.validators import MaxValueValidator, MinValueValidator

from django.conf import settings
from django.db import models

CARACTERES_CODE = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generer_code():
    return "".join(secrets.choice(CARACTERES_CODE) for _ in range(6))


class TP(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    titre = models.CharField(max_length=200)
    consignes = models.TextField(blank=True)
    experience = models.ForeignKey(
        "catalogue.Experience", on_delete=models.PROTECT, related_name="tps"
    )
    professeur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tps_crees"
    )
    classe = models.ForeignKey(
        "scolarite.Classe",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="tps",
    )
    code = models.CharField(max_length=8, unique=True, editable=False, blank=True)
    date_limite = models.DateTimeField(null=True, blank=True)
    nb_tentatives_max = models.PositiveSmallIntegerField(default=3)
    duree_minutes = models.PositiveSmallIntegerField(
        default=60, validators=[MinValueValidator(5), MaxValueValidator(240)]
    )
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.code:
            code = generer_code()
            while TP.objects.filter(code=code).exists():
                code = generer_code()
            self.code = code
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.titre} ({self.code})"


class Participation(models.Model):
    class Statut(models.TextChoices):
        EN_COURS = "en_cours", "En cours"
        SOUMIS = "soumis", "Soumis"
        NOTE = "note", "Noté"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tp = models.ForeignKey(TP, on_delete=models.CASCADE, related_name="participations")
    eleve = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="participations"
    )
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_COURS)
    note = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    commentaire_professeur = models.TextField(blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    debut_epreuve = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tp", "eleve"], name="participation_unique_par_tp_et_eleve"
            )
        ]

    def __str__(self):
        return f"{self.eleve} - {self.tp}"


class CompteRendu(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    participation = models.OneToOneField(
        Participation, on_delete=models.CASCADE, related_name="compte_rendu"
    )
    observations = models.TextField(blank=True)
    equation = models.TextField(blank=True)
    conclusion = models.TextField(blank=True)
    resume_ia = models.TextField(blank=True)
    date_soumission = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Compte rendu de {self.participation}"