from django.contrib.auth.models import User
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class LostFoundItem(models.Model):
    REPORT_TYPE_FOUND = 'FOUND'
    REPORT_TYPE_LOST = 'LOST'
    REPORT_TYPE_CHOICES = [
        (REPORT_TYPE_FOUND, 'Found Item'),
        (REPORT_TYPE_LOST, 'Lost Item'),
    ]

    STATUS_UNCLAIMED = 'UNCLAIMED'
    STATUS_PENDING = 'PENDING'
    STATUS_RETURNED = 'RETURNED'
    STATUS_CHOICES = [
        (STATUS_UNCLAIMED, 'Unclaimed'),
        (STATUS_PENDING, 'Claim Pending'),
        (STATUS_RETURNED, 'Returned'),
    ]

    tracking_code = models.CharField(max_length=20, unique=True, blank=True)
    title = models.CharField(max_length=150)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='items',
    )
    report_type = models.CharField(max_length=10, choices=REPORT_TYPE_CHOICES)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UNCLAIMED,
    )
    location = models.CharField(max_length=150)
    date_reported = models.DateField()
    description = models.TextField()
    verification_hint = models.CharField(max_length=255)
    image = models.ImageField(upload_to='items/', blank=True, null=True)
    reported_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reported_items',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            existing_codes = LostFoundItem.objects.filter(
                tracking_code__startswith='UA-LF-'
            ).values_list('tracking_code', flat=True)
            max_num = 0
            for code in existing_codes:
                suffix = code.removeprefix('UA-LF-')
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
            self.tracking_code = f'UA-LF-{max_num + 1:04d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.tracking_code} - {self.title}'


class ClaimRequest(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Review'),
        (STATUS_APPROVED, 'Approved for Pickup'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    item = models.ForeignKey(
        LostFoundItem,
        on_delete=models.CASCADE,
        related_name='claims',
    )
    claimant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='claims',
    )
    proof_description = models.TextField()
    claim_code = models.CharField(max_length=20, unique=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def save(self, *args, **kwargs):
        if not self.claim_code:
            existing_codes = ClaimRequest.objects.filter(
                claim_code__startswith='CLM-'
            ).values_list('claim_code', flat=True)
            max_num = 0
            for code in existing_codes:
                suffix = code.removeprefix('CLM-')
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
            self.claim_code = f'CLM-{max_num + 1:04d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.claim_code} - {self.item.title} ({self.claimant.username})'
