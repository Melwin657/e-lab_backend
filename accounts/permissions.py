from rest_framework.permissions import BasePermission

from .models import Utilisateur


class RoleRequis(BasePermission):
    roles = ()

    def has_permission(self, request, view):
        utilisateur = request.user
        return bool(
            utilisateur
            and utilisateur.is_authenticated
            and utilisateur.est_valide
            and utilisateur.role in self.roles
        )


class EstEleve(RoleRequis):
    roles = (Utilisateur.Role.ELEVE,)


class EstProfesseur(RoleRequis):
    roles = (Utilisateur.Role.PROFESSEUR,)


class EstAdmin(RoleRequis):
    roles = (Utilisateur.Role.ADMIN,)


class EstProfesseurOuAdmin(RoleRequis):
    roles = (Utilisateur.Role.PROFESSEUR, Utilisateur.Role.ADMIN)