import secrets
import uuid

from django.conf import settings
from django.db import models

CARACTERES_CODE = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generer_code():
    return "".join(secrets.choice(CARACTERES_CODE) for _ in range(6))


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


class TP(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    titre = models.CharField(max_length=200)
    consignes = models.TextField(blank=True)
    experience = models.ForeignKey(
        Experience, on_delete=models.PROTECT, related_name="tps"
    )
    professeur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tps_crees"
    )
    classe = models.ForeignKey(
        Classe, null=True, blank=True, on_delete=models.SET_NULL, related_name="tps"
    )
    code = models.CharField(max_length=8, unique=True, editable=False, blank=True)
    date_limite = models.DateTimeField(null=True, blank=True)
    nb_tentatives_max = models.PositiveSmallIntegerField(default=3)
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

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tp", "eleve"], name="participation_unique_par_tp_et_eleve"
            )
        ]

    def __str__(self):
        return f"{self.eleve} - {self.tp}"


class Tentative(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    eleve = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tentatives"
    )
    experience = models.ForeignKey(
        Experience, on_delete=models.CASCADE, related_name="tentatives"
    )
    participation = models.ForeignKey(
        Participation,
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