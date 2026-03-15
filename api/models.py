from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')])
    created_at = models.DateTimeField(auto_now_add=True)

class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

class Branch(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    total_seats = models.IntegerField()
    available_seats = models.IntegerField()
    
    def __str__(self):
        return f"{self.name} ({self.code})"

class AcademicMarks(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    # High School Marks
    hs_english = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    hs_math = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    hs_science = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    hs_social = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    hs_hindi = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    hs_total = models.IntegerField(editable=False)
    
    # 10+2 Marks
    stream = models.CharField(max_length=20, choices=[
        ('PCM', 'Physics, Chemistry, Mathematics'),
        ('PCB', 'Physics, Chemistry, Biology'),
        ('Commerce', 'Commerce'),
        ('Arts', 'Arts'),
    ])
    subject1 = models.CharField(max_length=50)
    subject1_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    subject2 = models.CharField(max_length=50)
    subject2_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    subject3 = models.CharField(max_length=50)
    subject3_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    subject4 = models.CharField(max_length=50)
    subject4_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    subject5 = models.CharField(max_length=50)
    subject5_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    twelfth_total = models.IntegerField(editable=False)
    
    def save(self, *args, **kwargs):
        self.hs_total = self.hs_english + self.hs_math + self.hs_science + self.hs_social + self.hs_hindi
        self.twelfth_total = (self.subject1_marks + self.subject2_marks + 
                             self.subject3_marks + self.subject4_marks + self.subject5_marks)
        super().save(*args, **kwargs)

class SeatAllocation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('allocated', 'Allocated'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    preferred_branch1 = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='first_preference')
    preferred_branch2 = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='second_preference')
    allocated_branch = models.ForeignKey(Branch, on_delete=models.CASCADE, null=True, blank=True, related_name='allocated_students')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    allocated_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    receipt_image = models.ImageField(upload_to='payment_receipts/')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)

class OfferLetter(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
    letter_pdf = models.FileField(upload_to='offer_letters/')
    generated_at = models.DateTimeField(auto_now_add=True)

class OTP(models.Model):
    phone = models.CharField(max_length=15)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']