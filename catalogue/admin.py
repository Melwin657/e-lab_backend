from django.contrib import admin

from .models import Experience, Materiel, Reactif

admin.site.register([Reactif, Materiel, Experience])