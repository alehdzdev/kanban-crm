# Django
from django.urls import path, include

# ThirdParty
from rest_framework.routers import DefaultRouter

# Local
from crm.views import (
    ContactViewSet,
    CustomerViewSet,
    DealViewSet,
    InteractionViewSet,
    LeadViewSet,
    PipelineStageViewSet,
    register,
)


router = DefaultRouter()
router.register(r"customers", CustomerViewSet)
router.register(r"contacts", ContactViewSet)
router.register(r"interactions", InteractionViewSet)
router.register(r"leads", LeadViewSet)
router.register(r"deals", DealViewSet)
router.register(r"pipeline-stages", PipelineStageViewSet)

urlpatterns = [
    path("register/", register, name="register"),
    path("", include(router.urls)),
]
