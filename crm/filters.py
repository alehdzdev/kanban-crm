# Third Party
import django_filters

# Local
from crm.models import Customer, Contact, Lead, Interaction


class CustomerFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")
    email = django_filters.CharFilter(lookup_expr="icontains")
    company = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Customer
        fields = ["name", "email", "company"]


class ContactFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(lookup_expr="icontains")
    last_name = django_filters.CharFilter(lookup_expr="icontains")
    email = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Contact
        fields = ["first_name", "last_name", "email"]


class InteractionFilter(django_filters.FilterSet):
    interaction_date_to = django_filters.DateTimeFilter(
        lookup_expr="lte", field_name="interaction_date"
    )
    interaction_date_from = django_filters.DateTimeFilter(
        lookup_expr="gte", field_name="interaction_date"
    )

    class Meta:
        model = Interaction
        fields = [
            "customer",
            "contact",
            "interaction_type",
            "interaction_date_to",
            "interaction_date_from",
        ]


class LeadFilter(django_filters.FilterSet):
    class Meta:
        model = Lead
        fields = [
            "name",
            "email",
            "company",
            "status",
            "source",
            "estimated_value",
        ]
