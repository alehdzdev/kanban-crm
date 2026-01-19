# Django
from django.contrib.auth.models import User
from django.db.models import Max

# ThirdParty
from rest_framework import serializers

# Local
from crm.models import Customer, Contact, Deal, Interaction, Lead, PipelineStage


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "first_name", "last_name")

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
        )
        return user


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer for Customer model"""

    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )
    contacts_count = serializers.SerializerMethodField()

    class Meta:
        model = Customer
        fields = "__all__"
        read_only_fields = ("created_by", "created_at", "updated_at")

    def get_contacts_count(self, obj) -> int:
        return obj.contacts.count()


class ContactSerializer(serializers.ModelSerializer):
    """Serializer for Contact model"""

    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )
    customer_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Customer.objects.all(), source="customers", required=False
    )

    class Meta:
        model = Contact
        fields = "__all__"
        read_only_fields = ("created_by", "created_at", "updated_at")


class InteractionSerializer(serializers.ModelSerializer):
    """Serializer for Interaction model"""

    customer_name = serializers.CharField(source="customer.name", read_only=True)
    contact_name = serializers.SerializerMethodField()
    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )

    class Meta:
        model = Interaction
        fields = "__all__"
        read_only_fields = ("created_by", "created_at", "updated_at")

    def get_contact_name(self, obj) -> str | None:
        if obj.contact:
            return f"{obj.contact.first_name} {obj.contact.last_name}"
        return None


class LeadSerializer(serializers.ModelSerializer):
    """Serializer for Lead model"""

    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )

    class Meta:
        model = Lead
        fields = "__all__"
        read_only_fields = ("created_by", "created_at", "updated_at")


class DealSerializer(serializers.ModelSerializer):
    """Serializer for Deal model"""

    customer_name = serializers.CharField(source="customer.name", read_only=True)
    stage_name = serializers.CharField(source="stage.name", read_only=True)
    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )

    class Meta:
        model = Deal
        fields = "__all__"
        read_only_fields = ("created_by", "created_at", "updated_at")


class PipelineStageSerializer(serializers.ModelSerializer):
    """Serializer for PipelineStage model"""

    deals = DealSerializer(many=True, read_only=True)
    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )

    class Meta:
        model = PipelineStage
        fields = "__all__"
        read_only_fields = ("created_by", "created_at", "updated_at")

    def create(self, validated_data):
        max_order = PipelineStage.objects.aggregate(Max("order"))["order__max"] or 0
        validated_data["order"] = max_order + 1
        return super().create(validated_data)
