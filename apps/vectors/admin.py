from django.contrib import admin
from .models import VectorEntry


@admin.register(VectorEntry)
class VectorEntryAdmin(admin.ModelAdmin):
    # Dynamically show all concrete model fields in the changelist
    def get_list_display(self, request):
        return tuple(f.name for f in self.model._meta.fields)
