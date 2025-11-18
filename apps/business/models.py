from django.db import models

class Business(models.Model):
    name_en = models.CharField(max_length=255, null=False, blank=False)
    name_ar = models.CharField(max_length=255, null=False, blank=False)
    class Meta:
        db_table = "businesses"
