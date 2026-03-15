import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import Branch

# Create branches
branches = [
    {'name': 'Computer Science Engineering', 'code': 'CSE', 'total_seats': 60, 'available_seats': 60},
    {'name': 'Information Technology', 'code': 'IT', 'total_seats': 60, 'available_seats': 60},
    {'name': 'Electronics and Communication Engineering', 'code': 'ECE', 'total_seats': 60, 'available_seats': 60},
    {'name': 'Mechanical Engineering', 'code': 'ME', 'total_seats': 60, 'available_seats': 60},
    {'name': 'Civil Engineering', 'code': 'CE', 'total_seats': 60, 'available_seats': 60},
    {'name': 'Electrical Engineering', 'code': 'EE', 'total_seats': 60, 'available_seats': 60},
]

for branch_data in branches:
    branch, created = Branch.objects.get_or_create(
        code=branch_data['code'],
        defaults=branch_data
    )
    if created:
        print(f"Created branch: {branch.name}")
    else:
        print(f"Branch already exists: {branch.name}")

print("Initial data creation completed!")