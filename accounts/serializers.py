from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Etablissement, Utilisateur


class EtablissementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Etablissement
        fields = ("id", "nom", "ville")


class UtilisateurSerializer(serializers.ModelSerializer):
    etablissement = EtablissementSerializer(read_only=True)

    class Meta:
        model = Utilisateur
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "matricule",
            "etablissement",
            "est_valide",
        )
        read_only_fields = fields


class InscriptionSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(
        choices=[
            (Utilisateur.Role.ELEVE, "Élève"),
            (Utilisateur.Role.PROFESSEUR, "Professeur"),
        ]
    )
    etablissement = serializers.PrimaryKeyRelatedField(
        queryset=Etablissement.objects.all(), required=False, allow_null=True
    )

    class Meta:
        model = Utilisateur
        fields = (
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "role",
            "matricule",
            "etablissement",
        )
        read_only_fields = ("id",)
        extra_kwargs = {
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
        }

    def validate_email(self, valeur):
        valeur = valeur.lower()
        if Utilisateur.objects.filter(email__iexact=valeur).exists():
            raise serializers.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return valeur

    def create(self, donnees):
        mot_de_passe = donnees.pop("password")
        utilisateur = Utilisateur(username=donnees["email"], **donnees)
        utilisateur.est_valide = donnees["role"] != Utilisateur.Role.PROFESSEUR
        utilisateur.set_password(mot_de_passe)
        utilisateur.save()
        return utilisateur


class ConnexionSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, utilisateur):
        jeton = super().get_token(utilisateur)
        jeton["role"] = utilisateur.role
        return jeton

    def validate(self, attrs):
        attrs[self.username_field] = attrs[self.username_field].lower()
        donnees = super().validate(attrs)
        if not self.user.est_valide:
            raise AuthenticationFailed(
                "Votre compte est en attente de validation par l'administrateur."
            )
        donnees["utilisateur"] = UtilisateurSerializer(self.user).data
        return donnees