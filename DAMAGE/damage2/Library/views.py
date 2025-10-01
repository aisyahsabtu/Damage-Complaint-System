from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def homepage_view(request):
    return render(request, 'homepage.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.user_type == 'admin':
                return redirect('admin_dashboard')  # NEW: Redirect to admin dashboard
            else:
                return redirect('dashboard')        # Student/teacher dashboard
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


@login_required
def dashboard_view(request):
    return render(request, 'dashboard.html')

def logout_view(request):
    logout(request)
    return redirect('homepage')



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ComplaintForm
from .models import Complaint

@login_required
def submit_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.save()
            return redirect('view_complaints')
    else:
        form = ComplaintForm()
    return render(request, 'submit_complaint.html', {'form': form})

@login_required
def view_complaints(request):
    # Only show complaints created by the logged-in user
    complaints = Complaint.objects.filter(user=request.user).order_by('-date_submitted')
    return render(request, 'view_complaints.html', {'complaints': complaints})

@login_required
def delete_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id, user=request.user)
    complaint.delete()
    messages.success(request, "Complaint deleted.")
    return redirect('view_complaints')


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Complaint
from django.db.models import Q
from django.utils.dateparse import parse_date
from reportlab.pdfgen import canvas  # install with pip install reportlab

@login_required
def admin_dashboard(request):
    if request.user.user_type != 'admin':
        return redirect('login')

    return render(request, 'admin_dashboard.html')

@login_required
def update_complaints(request):
    if request.user.user_type != 'admin':
        return redirect('login')

    complaints = Complaint.objects.all()
    if request.method == "POST":
        complaint_id = request.POST.get('complaint_id')
        new_status = request.POST.get('status')
        complaint = Complaint.objects.get(id=complaint_id)
        complaint.status = new_status
        complaint.save()
    return render(request, 'update_complaints.html', {'complaints': complaints})


from django.http import HttpResponse
from reportlab.pdfgen import canvas

from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from .models import Complaint
from django.contrib.auth.decorators import login_required

import os
import requests
from io import BytesIO
from datetime import timedelta

from django.conf import settings
from django.http import HttpResponse
from django.utils import timezone
from django.contrib.auth.decorators import login_required

import os
import requests
from io import BytesIO
from datetime import timedelta

from django.conf import settings
from django.http import HttpResponse
from django.utils import timezone
from django.contrib.auth.decorators import login_required

import os
import requests
from io import BytesIO
from datetime import timedelta

from django.conf import settings
from django.http import HttpResponse
from django.utils import timezone
from django.contrib.auth.decorators import login_required

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import Table, TableStyle, Image as PlatypusImage
from reportlab.lib.utils import ImageReader

from .models import Complaint


@login_required
def generate_report(request):
    if request.user.user_type != 'admin':
        return redirect('login')

    report_type = request.GET.get('report_type', 'daily')
    today = timezone.now().date()

    # === Filter complaints ===
    if report_type == 'daily':
        complaints = Complaint.objects.filter(date_submitted__date=today)
    elif report_type == 'weekly':
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        complaints = Complaint.objects.filter(date_submitted__date__range=(start_of_week, end_of_week))
    elif report_type == 'monthly':
        complaints = Complaint.objects.filter(date_submitted__month=today.month, date_submitted__year=today.year)
    else:
        complaints = Complaint.objects.none()

    # === Prepare PDF ===
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="complaint_report_{report_type}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # === Download logos ===
    def get_image_reader(url):
        try:
            r = requests.get(url)
            if r.status_code == 200:
                return ImageReader(BytesIO(r.content))
        except:
            return None
        return None

    school_logo = get_image_reader("https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS3yTec8hqt0qod54Y4aLKXy2sYh2HDJb6w-p6eMbWqbedL8z0X9StamFAjFsK25B--ic4&usqp=CAU")
    system_logo = get_image_reader("https://i.pinimg.com/736x/2c/77/5d/2c775df112d5b0360260492ec76587da.jpg")

    # === Header & logos ===
    if school_logo:
        p.drawImage(school_logo, x=2 * cm, y=height - 3.5 * cm, width=3 * cm, height=3 * cm, preserveAspectRatio=True, mask='auto')
    if system_logo:
        p.drawImage(system_logo, x=width - 5 * cm, y=height - 3.5 * cm, width=3 * cm, height=3 * cm, preserveAspectRatio=True, mask='auto')

    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, height - 5 * cm, f"Complaint Report ({report_type.capitalize()}) - SMK Seri Menanti")

    # === Complaint table ===
    data = [['ID', 'Title', 'Status', 'Date Submitted']]
    for complaint in complaints:
        data.append([
            str(complaint.id),
            complaint.title,
            complaint.status.replace('_', ' ').title(),
            complaint.date_submitted.strftime('%Y-%m-%d %H:%M')
        ])
    if len(data) == 1:
        data.append(['-', 'No complaints found for this period.', '-', '-'])

    table = Table(data, colWidths=[2 * cm, 6 * cm, 4 * cm, 5 * cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    table.wrapOn(p, width, height)
    table_height = len(data) * 18
    table.drawOn(p, 2 * cm, height - 6 * cm - table_height)

    # === New page for attachment section ===
    p.showPage()
    p.setFont("Helvetica-Bold", 13)
    p.drawString(2 * cm, height - 2.5 * cm, "Complaint Attachments")

    # === Build attachment table ===
    attachment_data = [['ID', 'Title', 'Attachment']]

    for complaint in complaints:
        if hasattr(complaint, 'photo') and complaint.photo:
            try:
                photo_path = os.path.join(settings.MEDIA_ROOT, complaint.photo.name)
                if os.path.exists(photo_path):
                    # Create image reader for scaling
                    img = PlatypusImage(photo_path, width=4 * cm, height=4 * cm)
                    attachment_data.append([
                        str(complaint.id),
                        complaint.title,
                        img
                    ])
            except Exception as e:
                print(f"Error loading image for complaint {complaint.id}: {e}")

    if len(attachment_data) == 1:
        attachment_data.append(['-', '-', 'No attachments available'])

    attachment_table = Table(attachment_data, colWidths=[2 * cm, 6 * cm, 8 * cm])
    attachment_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))

    attachment_table.wrapOn(p, width, height)
    attachment_table.drawOn(p, 2 * cm, height - 4 * cm - len(attachment_data) * 5 * cm)

    p.showPage()
    p.save()
    return response






from django.shortcuts import render
from .models import Complaint
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from django.utils.dateparse import parse_date

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils.dateparse import parse_date
from .models import Complaint

@login_required
def search_complaints_by_date(request):
    if request.user.user_type != 'admin':
        return redirect('login')
    return render(request, 'search_complaints_by_date.html')

@login_required
def search_complaints_results(request):
    if request.user.user_type != 'admin':
        return redirect('login')

    from_date = request.GET.get('from')
    to_date = request.GET.get('to')
    complaints = []

    if from_date and to_date:
        start_date = parse_date(from_date)
        end_date = parse_date(to_date)

        if start_date and end_date:
            complaints = Complaint.objects.filter(
                date_submitted__date__range=(start_date, end_date)
            ).select_related('user').order_by('date_submitted')  # Ascending order

    return render(request, 'search_complaints_results.html', {
        'complaints': complaints,
        'from_date': from_date,
        'to_date': to_date
    })



@login_required
def report_options(request):
    if request.user.user_type != 'admin':
        return redirect('login')
    return render(request, 'report_options.html')

@login_required
def submit_complaint(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        location = request.POST.get('location')
        category = request.POST.get('category')
        photo = request.FILES.get('photo')  # <-- handle uploaded photo

        Complaint.objects.create(
            user=request.user,
            title=title,
            description=description,
            location=location,
            category=category,
            photo=photo  # save photo
        )
        return redirect('dashboard')  # or anywhere
    return render(request, 'submit_complaint.html')

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import CustomUser
from .forms import CustomUserForm
from django.contrib import messages

@login_required
def manage_users(request):
    if request.user.user_type != 'admin':
        return redirect('home')

    user_type = request.GET.get('user_type', '')
    if user_type:
        users = CustomUser.objects.filter(user_type=user_type)
    else:
        users = CustomUser.objects.all()
    return render(request, 'manage_users.html', {'users': users})

@login_required
def add_user(request):
    if request.user.user_type != 'admin':
        return redirect('home')
    if request.method == 'POST':
        form = CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User added successfully.')
            return redirect('manage_users')
    else:
        form = CustomUserForm()
    return render(request, 'add_user.html', {'form': form})

@login_required
def edit_user(request, user_id):
    if request.user.user_type != 'admin':
        return redirect('home')
    user = get_object_or_404(CustomUser, id=user_id)
    if request.method == 'POST':
        form = CustomUserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated successfully.')
            return redirect('manage_users')
    else:
        form = CustomUserForm(instance=user)
    return render(request, 'edit_user.html', {'form': form, 'user_id': user.id})

@login_required
def delete_user(request, user_id):
    if request.user.user_type != 'admin':
        return redirect('home')
    user = get_object_or_404(CustomUser, id=user_id)
    user.delete()
    messages.success(request, 'User deleted successfully.')
    return redirect('manage_users')

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from io import BytesIO
from .models import Complaint
from django.utils.dateparse import parse_date
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

  # Or wherever you put the code above

@login_required
def download_pdf_report(request):
    if request.user.user_type != 'admin':
        return redirect('login')

    if request.method == 'POST':
        from_date = parse_date(request.POST.get('from_date'))
        to_date = parse_date(request.POST.get('to_date'))
        complaints = Complaint.objects.filter(date_submitted__date__range=(from_date, to_date)).select_related('user')

        buffer = generate_complaint_report_pdf(complaints, from_date, to_date)
        return HttpResponse(buffer, content_type='application/pdf')

    return redirect('search_complaints_by_date')


from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from io import BytesIO
import os

def generate_complaint_report_pdf(complaints, from_date, to_date):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Add school and system logo
    logo_school_url = "https://i.pinimg.com/736x/2c/77/5d/2c775df112d5b0360260492ec76587da.jpg"
    logo_system_url = "https://i.pinimg.com/736x/2c/77/5d/2c775df112d5b0360260492ec76587da.jpg"  # Replace with real system logo if different

    try:
        school_logo = Image(logo_school_url, width=50, height=50)
        system_logo = Image(logo_system_url, width=50, height=50)
        logo_table = Table([[school_logo, Paragraph("SMK Seri Menanti - Complaint Report", styles['Title']), system_logo]],
                           colWidths=[60, 400, 60])
        elements.append(logo_table)
        elements.append(Spacer(1, 20))
    except:
        elements.append(Paragraph("SMK Seri Menanti - Complaint Report", styles['Title']))
        elements.append(Spacer(1, 12))

    # Date Range
    elements.append(Paragraph(f"<b>Date Range:</b> {from_date} to {to_date}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Complaint Table Data
    table_data = [['ID', 'User', 'Title', 'Location', 'Category', 'Status', 'Date Submitted']]
    for c in complaints:
        table_data.append([
            str(c.id),
            c.user.username,
            c.title,
            c.location,
            c.get_category_display(),
            c.get_status_display(),
            c.date_submitted.strftime('%Y-%m-%d'),
        ])

    table = Table(table_data, repeatRows=1, colWidths=[30, 60, 80, 70, 70, 70, 70])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#fdd835")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)
    return buffer

