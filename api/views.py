from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.utils import timezone
from django.http import HttpResponse
from django.views.generic import TemplateView
from django.views.decorators.csrf import csrf_exempt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
import random
from datetime import timedelta
from .models import *
from .serializers import *

# OTP Views
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def send_otp(request):
    phone = request.data.get('phone')
    
    if not phone or len(phone) != 10 or not phone.isdigit():
        return Response({'message': 'Valid 10-digit phone number required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Generate 6-digit OTP
    otp_code = str(random.randint(100000, 999999))
    
    # Save OTP
    OTP.objects.create(phone=phone, otp_code=otp_code)
    
    # TODO: Configure SMS service (Twilio/MSG91/AWS SNS)
    # Example for Twilio:
    # from twilio.rest import Client
    # client = Client('ACCOUNT_SID', 'AUTH_TOKEN')
    # message = client.messages.create(
    #     body=f'Your CounselPro OTP is: {otp_code}',
    #     from_='+1234567890',
    #     to=f'+91{phone}'
    # )
    
    # For now, print to console
    print(f"\n=== OTP for +91{phone}: {otp_code} ===")
    print(f"Message: Your CounselPro verification OTP is {otp_code}. Valid for 10 minutes.\n")
    
    return Response({
        'message': 'OTP sent successfully',
        'otp': otp_code  # Remove this line in production
    })

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    phone = request.data.get('phone')
    otp_code = request.data.get('otp')
    
    try:
        otp = OTP.objects.filter(
            phone=phone,
            otp_code=otp_code,
            is_verified=False,
            created_at__gte=timezone.now() - timedelta(minutes=10)
        ).first()
        
        if otp:
            otp.is_verified = True
            otp.save()
            return Response({'message': 'OTP verified successfully'})
        else:
            return Response({'error': 'Invalid or expired OTP'}, status=status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'error': 'Verification failed'}, status=status.HTTP_400_BAD_REQUEST)

# OAuth Views
@api_view(['GET'])
@permission_classes([AllowAny])
def google_auth(request):
    from django.conf import settings
    from urllib.parse import urlencode
    
    client_id = getattr(settings, 'SOCIAL_AUTH_GOOGLE_OAUTH2_KEY', None)
    
    # Check if configured
    if not client_id or client_id in ['your-google-client-id', 'YOUR_GOOGLE_CLIENT_ID_HERE']:
        return Response({
            'error': 'not_configured',
            'message': 'Google OAuth not configured. Follow GOOGLE_SETUP.txt or use regular login.'
        }, status=status.HTTP_200_OK)
    
    redirect_uri = 'http://127.0.0.1:8000/api/auth/google/callback/'
    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'access_type': 'offline',
        'prompt': 'consent'
    }
    auth_url = f'https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}'
    
    return Response({'auth_url': auth_url})

@api_view(['GET'])
@permission_classes([AllowAny])
def google_callback(request):
    from django.conf import settings
    from google.oauth2 import id_token
    from google.auth.transport import requests as google_requests
    import requests
    
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'No authorization code'}, status=status.HTTP_400_BAD_REQUEST)
    
    client_id = settings.SOCIAL_AUTH_GOOGLE_OAUTH2_KEY
    client_secret = settings.SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET
    redirect_uri = 'http://127.0.0.1:8000/api/auth/google/callback/'
    
    # Exchange code for token
    token_url = 'https://oauth2.googleapis.com/token'
    token_data = {
        'code': code,
        'client_id': client_id,
        'client_secret': client_secret,
        'redirect_uri': redirect_uri,
        'grant_type': 'authorization_code'
    }
    
    token_response = requests.post(token_url, data=token_data)
    token_json = token_response.json()
    
    if 'id_token' not in token_json:
        return Response({'error': 'Failed to get token'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Verify and decode ID token
    try:
        idinfo = id_token.verify_oauth2_token(
            token_json['id_token'],
            google_requests.Request(),
            client_id
        )
        
        email = idinfo['email']
        first_name = idinfo.get('given_name', '')
        last_name = idinfo.get('family_name', '')
        
        # Create or get user
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0],
                'first_name': first_name,
                'last_name': last_name
            }
        )
        
        # Create student profile if doesn't exist
        if not hasattr(user, 'studentprofile'):
            StudentProfile.objects.create(
                user=user,
                phone='0000000000',
                date_of_birth='2000-01-01',
                gender='O',
                address='Google Auth'
            )
        
        # Log user in
        login(request, user)
        
        # Redirect to frontend with success
        from django.shortcuts import redirect
        return redirect('/?google_login=success')
        
    except ValueError:
        return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def github_auth(request):
    from django.conf import settings
    from urllib.parse import urlencode
    
    client_id = getattr(settings, 'SOCIAL_AUTH_GITHUB_KEY', None)
    
    if not client_id or client_id == 'your-github-client-id':
        return Response({
            'error': 'not_configured',
            'message': 'GitHub OAuth not configured. Follow CONFIGURE_OAUTH.txt'
        }, status=status.HTTP_200_OK)
    
    redirect_uri = 'http://127.0.0.1:8000/api/auth/github/callback/'
    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'scope': 'user:email'
    }
    auth_url = f'https://github.com/login/oauth/authorize?{urlencode(params)}'
    
    return Response({'auth_url': auth_url})

@api_view(['GET'])
@permission_classes([AllowAny])
def github_callback(request):
    from django.conf import settings
    import requests
    
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'No authorization code'}, status=status.HTTP_400_BAD_REQUEST)
    
    client_id = settings.SOCIAL_AUTH_GITHUB_KEY
    client_secret = settings.SOCIAL_AUTH_GITHUB_SECRET
    
    # Exchange code for token
    token_url = 'https://github.com/login/oauth/access_token'
    token_data = {
        'client_id': client_id,
        'client_secret': client_secret,
        'code': code
    }
    
    token_response = requests.post(token_url, data=token_data, headers={'Accept': 'application/json'})
    token_json = token_response.json()
    
    if 'access_token' not in token_json:
        return Response({'error': 'Failed to get token'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Get user info
    user_response = requests.get(
        'https://api.github.com/user',
        headers={'Authorization': f"token {token_json['access_token']}"}
    )
    user_data = user_response.json()
    
    # Get email
    email_response = requests.get(
        'https://api.github.com/user/emails',
        headers={'Authorization': f"token {token_json['access_token']}"}
    )
    emails = email_response.json()
    email = next((e['email'] for e in emails if e['primary']), user_data.get('email'))
    
    # Create or get user
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            'username': user_data['login'],
            'first_name': user_data.get('name', '').split()[0] if user_data.get('name') else user_data['login'],
            'last_name': user_data.get('name', '').split()[-1] if user_data.get('name') and len(user_data.get('name', '').split()) > 1 else ''
        }
    )
    
    # Create student profile
    if not hasattr(user, 'studentprofile'):
        StudentProfile.objects.create(
            user=user,
            phone='0000000000',
            date_of_birth='2000-01-01',
            gender='O',
            address='GitHub Auth'
        )
    
    login(request, user)
    
    from django.shortcuts import redirect
    return redirect('/?github_login=success')

# Authentication Views
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def student_register(request):
    # OTP verification is handled on frontend
    serializer = StudentRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({'message': 'Student registered successfully'}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def admin_register(request):
    serializer = AdminRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({'message': 'Admin registered successfully'}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def firebase_login(request):
    email = request.data.get('email')
    name = request.data.get('name', '')
    uid = request.data.get('uid')
    
    if not email or not uid:
        return Response({'error': 'Invalid data'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create or get user
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            'username': email.split('@')[0],
            'first_name': name.split()[0] if name else email.split('@')[0],
            'last_name': name.split()[-1] if name and len(name.split()) > 1 else ''
        }
    )
    
    # Create student profile if doesn't exist
    if not hasattr(user, 'studentprofile'):
        StudentProfile.objects.create(
            user=user,
            phone='0000000000',
            date_of_birth='2000-01-01',
            gender='O',
            address='Firebase Auth'
        )
    
    # Log user in
    login(request, user)
    
    return Response({
        'message': 'Login successful',
        'user_type': 'student',
        'user_id': user.id,
        'username': user.username
    })

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user_type = request.data.get('user_type')
    
    user = authenticate(username=username, password=password)
    if user:
        if user_type == 'student' and hasattr(user, 'studentprofile'):
            login(request, user)
            return Response({
                'message': 'Login successful',
                'user_type': 'student',
                'user_id': user.id,
                'username': user.username
            })
        elif user_type == 'admin' and hasattr(user, 'adminprofile'):
            login(request, user)
            return Response({
                'message': 'Login successful',
                'user_type': 'admin',
                'user_id': user.id,
                'username': user.username
            })
    
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

# Student Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_dashboard(request):
    try:
        student = request.user.studentprofile
        data = {
            'profile': StudentProfileSerializer(student).data,
            'has_marks': hasattr(student, 'academicmarks'),
            'has_preferences': hasattr(student, 'seatallocation'),
            'has_payment': hasattr(student, 'payment'),
            'has_offer': hasattr(student, 'offerletter'),
        }
        
        if hasattr(student, 'academicmarks'):
            data['marks'] = AcademicMarksSerializer(student.academicmarks).data
        
        if hasattr(student, 'seatallocation'):
            data['allocation'] = SeatAllocationSerializer(student.seatallocation).data
            
        if hasattr(student, 'payment'):
            data['payment'] = PaymentSerializer(student.payment).data
            
        return Response(data)
    except:
        return Response({'error': 'Student profile not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_marks(request):
    try:
        student = request.user.studentprofile
        serializer = AcademicMarksSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=student)
            return Response({'message': 'Marks submitted successfully'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'error': 'Student profile not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_preferences(request):
    try:
        student = request.user.studentprofile
        serializer = SeatAllocationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=student)
            return Response({'message': 'Preferences submitted successfully'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'error': 'Student profile not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_seat(request):
    try:
        student = request.user.studentprofile
        allocation = student.seatallocation
        if allocation.status == 'allocated':
            allocation.status = 'accepted'
            allocation.accepted_at = timezone.now()
            allocation.save()
            return Response({'message': 'Seat accepted successfully'})
        return Response({'error': 'No seat allocated'}, status=status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'error': 'Allocation not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_payment(request):
    try:
        student = request.user.studentprofile
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=student)
            return Response({'message': 'Payment submitted successfully'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'error': 'Student profile not found'}, status=status.HTTP_404_NOT_FOUND)

# Admin Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_dashboard(request):
    try:
        admin = request.user.adminprofile
        data = {
            'total_students': StudentProfile.objects.count(),
            'pending_allocations': SeatAllocation.objects.filter(status='pending').count(),
            'pending_payments': Payment.objects.filter(status='pending').count(),
        }
        return Response(data)
    except:
        return Response({'error': 'Admin profile not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def merit_list(request):
    students = StudentProfile.objects.filter(
        academicmarks__isnull=False
    ).select_related('user', 'academicmarks').order_by('-academicmarks__twelfth_total')
    
    data = []
    for student in students:
        student_data = {
            'id': student.id,
            'name': f"{student.user.first_name} {student.user.last_name}",
            'email': student.user.email,
            'total_marks': student.academicmarks.twelfth_total,
            'stream': student.academicmarks.stream,
            'has_preferences': hasattr(student, 'seatallocation'),
            'allocation_status': student.seatallocation.status if hasattr(student, 'seatallocation') else 'no_preferences'
        }
        
        if hasattr(student, 'seatallocation'):
            student_data['preferences'] = {
                'first': student.seatallocation.preferred_branch1.name,
                'second': student.seatallocation.preferred_branch2.name,
            }
            if student.seatallocation.allocated_branch:
                student_data['allocated_branch'] = student.seatallocation.allocated_branch.name
        
        data.append(student_data)
    
    return Response(data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def allocate_seat(request):
    student_id = request.data.get('student_id')
    branch_preference = request.data.get('branch_preference')  # 'first' or 'second'
    
    try:
        student = StudentProfile.objects.get(id=student_id)
        allocation = student.seatallocation
        
        if branch_preference == 'first':
            branch = allocation.preferred_branch1
        else:
            branch = allocation.preferred_branch2
        
        if branch.available_seats > 0:
            allocation.allocated_branch = branch
            allocation.status = 'allocated'
            allocation.allocated_at = timezone.now()
            allocation.save()
            
            branch.available_seats -= 1
            branch.save()
            
            return Response({'message': f'Seat allocated successfully to {branch.name}'})
        else:
            return Response({'error': 'No seats available'}, status=status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'error': 'Student or allocation not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_payment(request):
    payment_id = request.data.get('payment_id')
    action = request.data.get('action')  # 'verify' or 'reject'
    
    try:
        payment = Payment.objects.get(id=payment_id)
        if action == 'verify':
            payment.status = 'verified'
            payment.verified_at = timezone.now()
        else:
            payment.status = 'rejected'
        payment.save()
        
        return Response({'message': f'Payment {action}d successfully'})
    except:
        return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_offer_letter(request):
    student_id = request.data.get('student_id')
    
    try:
        student = StudentProfile.objects.get(id=student_id)
        
        # Generate PDF
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        p.drawString(100, 750, "OFFER LETTER")
        p.drawString(100, 700, f"Dear {student.user.first_name} {student.user.last_name},")
        p.drawString(100, 650, "Congratulations! You have been allocated a seat in:")
        p.drawString(100, 600, f"Branch: {student.seatallocation.allocated_branch.name}")
        p.drawString(100, 550, f"Total Marks: {student.academicmarks.twelfth_total}")
        p.drawString(100, 500, "Please report to the college on the specified date.")
        p.drawString(100, 350, "Best Regards,")
        p.drawString(100, 300, "Admission Committee")
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        offer_letter, created = OfferLetter.objects.get_or_create(student=student)
        
        return Response({'message': 'Offer letter generated successfully'})
    except:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)

# Utility Views
@api_view(['GET'])
@permission_classes([AllowAny])
def get_branches(request):
    branches = Branch.objects.all()
    serializer = BranchSerializer(branches, many=True)
    return Response(serializer.data)

class IndexView(TemplateView):
    template_name = 'index.html'