from django.contrib import admin
from .models import Business


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    def get_list_display(self, request):
        return tuple(f.name for f in self.model._meta.fields)
