from django.db.models import Prefetch, Sum, Count
from django.db.models.functions import TruncMonth

# ThirdParty
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

# Local
from crm.filters import (
    CustomerFilter,
    ContactFilter,
    InteractionFilter,
    LeadFilter,
)
from crm.models import Customer, Contact, Deal, Interaction, Lead, PipelineStage
from crm.serializers import (
    ContactSerializer,
    CustomerSerializer,
    DealSerializer,
    InteractionSerializer,
    LeadSerializer,
    UserSerializer,
    PipelineStageSerializer,
)


def broadcast_kanban_event(event_type: str, payload: dict | None = None) -> None:
    """
    Send an event to kanban_board group notifying the frontend that an update have been made
    """
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return

    data = {"type": event_type}
    if payload:
        data["payload"] = payload

    async_to_sync(channel_layer.group_send)(
        "kanban_board",
        {
            "type": "kanban_event",
            "data": data,
        },
    )


@extend_schema(request=UserSerializer)
@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """Register a new user"""
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BaseModuleViewSet(viewsets.ModelViewSet):
    """
    Base ViewSet to handle common functionality for CRM modules
    """

    created_by_field = "created_by"

    def perform_create(self, serializer):
        serializer.save(**{self.created_by_field: self.request.user})

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if user.is_staff:
            return qs

        return qs.filter(**{self.created_by_field: user})


class CustomerViewSet(BaseModuleViewSet):
    """ViewSet for Customer CRUD operations"""

    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    filterset_class = CustomerFilter


class ContactViewSet(BaseModuleViewSet):
    """ViewSet for Contact CRUD operations"""

    queryset = Contact.objects.prefetch_related("customers").all()
    serializer_class = ContactSerializer
    filterset_class = ContactFilter


class InteractionViewSet(BaseModuleViewSet):
    """ViewSet for Interaction CRUD operations"""

    queryset = Interaction.objects.select_related("customer", "contact").all()
    serializer_class = InteractionSerializer
    filterset_class = InteractionFilter

    @action(detail=False, methods=["get"])
    def interactions_per_month(self, request):
        data = (
            Interaction.objects.annotate(month=TruncMonth("interaction_date"))
            .values("month")
            .annotate(total=Count("id"))
            .order_by("month")
        )
        return Response(data)


class LeadViewSet(BaseModuleViewSet):
    """ViewSet for Lead CRUD operations"""

    queryset = Lead.objects.all()
    serializer_class = LeadSerializer
    filterset_class = LeadFilter

    @action(detail=False, methods=["get"])
    def leads_by_status(self, request):
        data = (
            Lead.objects.values("status").annotate(total=Count("id")).order_by("status")
        )

        return Response(data)


class DealViewSet(BaseModuleViewSet):
    """ViewSet for Deal CRUD operations"""

    queryset = Deal.objects.select_related("customer", "stage").all()
    serializer_class = DealSerializer

    def get_queryset(self):
        return self.queryset.all()

    def perform_create(self, serializer):
        super().perform_create(serializer)
        broadcast_kanban_event("deal_created")

    def perform_update(self, serializer):
        super().perform_update(serializer)
        broadcast_kanban_event("deal_updated")

    def perform_destroy(self, instance):
        super().perform_destroy(instance)
        broadcast_kanban_event("deal_deleted")

    @action(detail=False, methods=["post"])
    def reorder(self, request):
        """
        Reorder deals inside a stage
        payload:
        {
            "stage": 3,
            "order": [10, 5, 7, 1]
        }
        """
        stage_id = request.data.get("stage")
        order_list = request.data.get("order", [])
        first_stage = PipelineStage.objects.order_by("order").first()

        if first_stage and stage_id == first_stage.id:
            deals = Deal.objects.filter(stage_id=stage_id).order_by("-amount")

            for index, deal in enumerate(deals):
                deal.order = index
                deal.save()

            broadcast_kanban_event(
                "deal_reordered",
                {"stage_id": stage_id, "mode": "amount_desc"},
            )

            return Response({"detail": "Deals reordered by amount desc"})

        for index, deal_id in enumerate(order_list):
            Deal.objects.filter(id=deal_id, stage_id=stage_id).update(order=index)

        broadcast_kanban_event(
            "deal_reordered",
            {"stage_id": stage_id, "order": order_list},
        )

        return Response({"detail": "Deals reordered"})

    @action(detail=False, methods=["get"])
    def deals_by_stage(self, request):
        stages = PipelineStage.objects.all().order_by("order")

        data = []
        for stage in stages:
            deals = Deal.objects.filter(stage=stage)
            data.append(
                {
                    "stage": stage.name,
                    "count": deals.count(),
                    "total_amount": deals.aggregate(total=Sum("amount"))["total"] or 0,
                    "color": stage.color,
                }
            )

        return Response(data)


class PipelineStageViewSet(BaseModuleViewSet):
    """ViewSet for PipelineStage CRUD operations"""

    queryset = (
        PipelineStage.objects.prefetch_related(
            Prefetch("deals", queryset=Deal.objects.order_by("order"))
        )
        .all()
        .order_by("order")
    )
    serializer_class = PipelineStageSerializer

    def get_queryset(self):
        return self.queryset.all()

    def perform_create(self, serializer):
        super().perform_create(serializer)
        broadcast_kanban_event("stage_created")

    def perform_update(self, serializer):
        super().perform_update(serializer)
        broadcast_kanban_event("stage_updated")

    def perform_destroy(self, instance):
        super().perform_destroy(instance)
        broadcast_kanban_event("stage_deleted")

    @action(detail=False, methods=["post"])
    def reorder(self, request):
        """
        Reorder pipeline stages based on the provided order list
        """
        order_list = request.data.get("order", [])
        for index, stage_id in enumerate(order_list):
            PipelineStage.objects.filter(id=stage_id).update(order=index)

        broadcast_kanban_event("stage_reordered", {"order": order_list})

        return Response({"detail": "Order updated"})
