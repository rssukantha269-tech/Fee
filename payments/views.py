from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Q
from .models import Student, Fee
from .forms import PaymentForm, VerificationForm

def student_portal(request, regno):
    student = get_object_or_404(Student, regno=regno)
    fees = Fee.objects.filter(student=student).order_by('-created_at')
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            fee = form.save(commit=False)
            fee.student = student
            fee.status = 'Paid'
            try:
                fee.save()
                messages.success(request, 'Payment marked as paid successfully!')
                return redirect('student_portal', regno=regno)
            except Exception as e:
                messages.error(request, f'Error: {str(e)}')
    else:
        form = PaymentForm()
    
    context = {
        'student': student,
        'fees': fees,
        'form': form,
        'total_due': student.total_due(),
        'total_paid': student.total_paid(),
    }
    return render(request, 'payments/student_portal.html', context)

def accounts_dashboard(request):
    fees = Fee.objects.all().order_by('-created_at')
    
    if request.method == 'POST':
        fee_id = request.POST.get('fee_id')
        fee = get_object_or_404(Fee, id=fee_id)
        form = VerificationForm(request.POST, instance=fee)
        if form.is_valid():
            form.save()
            messages.success(request, 'Payment status updated successfully!')
            return redirect('accounts_dashboard')
    else:
        form = VerificationForm()
    
    # Reports
    pending_dues = Fee.objects.filter(status='Due').aggregate(total=Sum('amount_due'))['total'] or 0
    unverified_payments = Fee.objects.filter(status='Paid').count()
    
    context = {
        'fees': fees,
        'form': form,
        'pending_dues': pending_dues,
        'unverified_payments': unverified_payments,
        'total_students': Student.objects.count(),
    }
    return render(request, 'payments/accounts_dashboard.html', context)

def payment_history(request, regno):
    student = get_object_or_404(Student, regno=regno)
    fees = Fee.objects.filter(student=student).order_by('-created_at')
    
    context = {
        'student': student,
        'fees': fees,
    }
    return render(request, 'payments/payment_history.html', context)

def reports(request):
    # Summary reports
    total_due = Fee.objects.filter(status='Due').aggregate(total=Sum('amount_due'))['total'] or 0
    total_paid = Fee.objects.filter(status='Paid').aggregate(total=Sum('amount_due'))['total'] or 0
    total_verified = Fee.objects.filter(status='Verified').aggregate(total=Sum('amount_due'))['total'] or 0
    
    # Student-wise dues
    student_dues = Student.objects.annotate(
        total_due=Sum('fee__amount_due', filter=Q(fee__status='Due'))
    ).filter(total_due__gt=0).order_by('-total_due')
    
    context = {
        'total_due': total_due,
        'total_paid': total_paid,
        'total_verified': total_verified,
        'student_dues': student_dues,
    }
    return render(request, 'payments/reports.html', context)