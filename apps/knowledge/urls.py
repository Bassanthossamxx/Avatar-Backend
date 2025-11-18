from django.urls import path
from .views import VectorInsertView, VectorQueryView

urlpatterns = [
    path("insert/", VectorInsertView.as_view(), name="vector-insert"),
    path("query/", VectorQueryView.as_view(), name="vector-query"),
]
