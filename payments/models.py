from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Student(models.Model):
    regno = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.regno} - {self.name}"
    
    def total_due(self):
        return self.fee_set.filter(status='Due').aggregate(total=models.Sum('amount_due'))['total'] or 0
    
    def total_paid(self):
        return self.fee_set.filter(status='Paid').aggregate(total=models.Sum('amount_due'))['total'] or 0
    
    def total_verified(self):
        return self.fee_set.filter(status='Verified').aggregate(total=models.Sum('amount_due'))['total'] or 0

class Fee(models.Model):
    STATUS_CHOICES = [
        ('Due', 'Due'),
        ('Paid', 'Paid'),
        ('Verified', 'Verified'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Due')
    paid_on = models.DateTimeField(null=True, blank=True)
    verified_on = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.student.regno} - ₹{self.amount_due} - {self.status}"
    
    def clean(self):
        # Prevent duplicate payment marking
        if self.status == 'Paid' and Fee.objects.filter(
            student=self.student, 
            amount_due=self.amount_due, 
            status='Paid'
        ).exclude(pk=self.pk).exists():
            raise ValidationError('Duplicate payment detected for this student and amount.')
    
    def save(self, *args, **kwargs):
        # Set timestamps automatically
        if self.status == 'Paid' and not self.paid_on:
            self.paid_on = timezone.now()
        if self.status == 'Verified' and not self.verified_on:
            self.verified_on = timezone.now()
        super().save(*args, **kwargs)