from django.contrib import admin

from .models import TP, CompteRendu, Participation


@admin.register(TP)
class TPAdmin(admin.ModelAdmin):
    list_display = ("titre", "code", "professeur", "date_limite", "actif")
    readonly_fields = ("code",)


admin.site.register([Participation, CompteRendu])