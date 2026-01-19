# Django
from django.db import models
from django.contrib.auth.models import User


class BaseModel(models.Model):
    """Abstract base model with common fields"""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="%(class)s_created"
    )

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class Customer(BaseModel):
    """Customer model to store customer information"""

    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=200, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Contact(BaseModel):
    """Contact model to store contact persons"""

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    position = models.CharField(max_length=100, blank=True)
    customers = models.ManyToManyField(Customer, related_name="contacts", blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Interaction(BaseModel):
    """Interaction model to track customer interactions"""

    INTERACTION_TYPES = [
        ("email", "Email"),
        ("phone", "Phone Call"),
        ("meeting", "Meeting"),
        ("other", "Other"),
    ]

    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="interactions"
    )
    contact = models.ForeignKey(
        Contact,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="interactions",
    )
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    subject = models.CharField(max_length=200)
    notes = models.TextField()
    interaction_date = models.DateTimeField()

    def __str__(self):
        return f"{self.interaction_type} - {self.customer.name} - {self.subject}"

    class Meta:
        ordering = ["-interaction_date"]


class Lead(BaseModel):
    """Lead model to track potential customers"""

    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("qualified", "Qualified"),
        ("converted", "Converted"),
        ("lost", "Lost"),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    source = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    estimated_value = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    def __str__(self):
        return f"{self.name} - {self.status}"


class PipelineStage(BaseModel):
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=7, default="#B2B2B2")

    def __str__(self):
        return f"{self.name} - Order {self.order}"


class Deal(BaseModel):
    """Deal model to track sales deals"""

    title = models.CharField(max_length=200)
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="deals"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    stage = models.ForeignKey(
        PipelineStage, on_delete=models.SET_NULL, null=True, related_name="deals"
    )
    order = models.PositiveIntegerField(default=0)
    expected_close_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.customer.name}"
