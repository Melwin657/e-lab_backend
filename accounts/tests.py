from types import SimpleNamespace

from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Utilisateur
from .permissions import EstEleve, EstProfesseur

MOT_DE_PASSE = "MotDePasse2026x"


class AuthentificationTests(APITestCase):
    def inscrire(self, email="eleve@example.com", role="eleve"):
        donnees = {
            "email": email,
            "password": MOT_DE_PASSE,
            "first_name": "Awa",
            "last_name": "Ngono",
            "role": role,
        }
        return self.client.post("/api/auth/inscription/", donnees, format="json")

    def connecter(self, email, mot_de_passe=MOT_DE_PASSE):
        donnees = {"email": email, "password": mot_de_passe}
        return self.client.post("/api/auth/connexion/", donnees, format="json")

    def test_inscription_eleve_puis_connexion(self):
        reponse = self.inscrire()
        self.assertEqual(reponse.status_code, status.HTTP_201_CREATED)
        reponse = self.connecter("eleve@example.com")
        self.assertEqual(reponse.status_code, status.HTTP_200_OK)
        self.assertIn("access", reponse.data)
        self.assertEqual(reponse.data["utilisateur"]["role"], "eleve")

    def test_inscription_comme_administrateur_refusee(self):
        reponse = self.inscrire(role="admin")
        self.assertEqual(reponse.status_code, status.HTTP_400_BAD_REQUEST)

    def test_email_deja_utilise_meme_en_majuscules(self):
        self.inscrire()
        reponse = self.inscrire(email="ELEVE@example.com")
        self.assertEqual(reponse.status_code, status.HTTP_400_BAD_REQUEST)

    def test_professeur_non_valide_ne_peut_pas_se_connecter(self):
        self.inscrire(email="prof@example.com", role="professeur")
        reponse = self.connecter("prof@example.com")
        self.assertEqual(reponse.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_professeur_valide_peut_se_connecter(self):
        self.inscrire(email="prof@example.com", role="professeur")
        Utilisateur.objects.filter(email="prof@example.com").update(est_valide=True)
        reponse = self.connecter("prof@example.com")
        self.assertEqual(reponse.status_code, status.HTTP_200_OK)

    def test_mauvais_mot_de_passe(self):
        self.inscrire()
        reponse = self.connecter("eleve@example.com", mot_de_passe="faux")
        self.assertEqual(reponse.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profil_refuse_sans_jeton(self):
        reponse = self.client.get("/api/auth/profil/")
        self.assertEqual(reponse.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profil_avec_jeton(self):
        self.inscrire()
        jeton = self.connecter("eleve@example.com").data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jeton}")
        reponse = self.client.get("/api/auth/profil/")
        self.assertEqual(reponse.status_code, status.HTTP_200_OK)
        self.assertEqual(reponse.data["email"], "eleve@example.com")

    def test_superutilisateur_recoit_le_role_admin(self):
        admin = Utilisateur.objects.create_superuser(
            username="root", email="root@example.com", password=MOT_DE_PASSE
        )
        self.assertEqual(admin.role, Utilisateur.Role.ADMIN)


class PermissionsRoleTests(SimpleTestCase):
    def requete(self, role, valide=True):
        utilisateur = SimpleNamespace(is_authenticated=True, role=role, est_valide=valide)
        return SimpleNamespace(user=utilisateur)

    def test_professeur_valide_autorise(self):
        self.assertTrue(EstProfesseur().has_permission(self.requete("professeur"), None))

    def test_eleve_refuse_pour_un_espace_professeur(self):
        self.assertFalse(EstProfesseur().has_permission(self.requete("eleve"), None))

    def test_professeur_non_valide_refuse(self):
        requete = self.requete("professeur", valide=False)
        self.assertFalse(EstProfesseur().has_permission(requete, None))

    def test_eleve_autorise_pour_un_espace_eleve(self):
        self.assertTrue(EstEleve().has_permission(self.requete("eleve"), None))
        