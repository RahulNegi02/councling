const API_URL = 'http://127.0.0.1:8000/api';
let currentUserType = null;
let selectedCollegesList = [];

const colleges = [
    'Birla Institute of Technology',
    'Bangalore Institute of Technology',
    'Bennett University',
    'Bharati Vidyapeeth College of Engineering',
    'Banaras Hindu University',
    'Anna University',
    'Amity University',
    'Aligarh Muslim University',
    'Chandigarh University',
    'Delhi Technological University',
    'Indian Institute of Technology Delhi',
    'Indian Institute of Technology Bombay',
    'Jadavpur University',
    'Jamia Millia Islamia',
    'Manipal Institute of Technology',
    'National Institute of Technology Karnataka',
    'SRM Institute of Science and Technology',
    'Vellore Institute of Technology'
];

function showLogin(type) {
    currentUserType = type;
    document.getElementById('loginTitle').textContent = type === 'student' ? 'Student Login' : 'Admin Login';
    document.getElementById('loginModal').style.display = 'block';
}

function showSignup(type) {
    currentUserType = type;
    document.getElementById('signupTitle').textContent = type === 'student' ? 'Student Registration' : 'Admin Registration';
    document.getElementById('adminFields').style.display = type === 'admin' ? 'block' : 'none';
    document.getElementById('signupModal').style.display = 'block';
}

function closeModal() {
    document.getElementById('loginModal').style.display = 'none';
    document.getElementById('signupModal').style.display = 'none';
    document.getElementById('loginForm').reset();
    document.getElementById('signupForm').reset();
    document.getElementById('otp').style.display = 'none';
}

async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const csrftoken = getCookie('csrftoken');
        const response = await fetch(`${API_URL}/auth/login/`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify({ username, password, user_type: currentUserType })
        });

        if (response.ok) {
            const data = await response.json();
            
            localStorage.setItem('currentUserEmail', username + '@example.com');
            localStorage.setItem('currentUserName', username);
            localStorage.setItem('currentUserPhone', '1234567890');
            
            showNotification('Login successful! Welcome back.', 'success');
            closeModal();
            document.getElementById('studentRegLink').style.display = 'none';
            document.getElementById('adminRegLink').style.display = 'none';
            document.getElementById('home').style.display = 'none';
            document.getElementById('features').style.display = 'none';
            document.getElementById('logoutLink').style.display = 'block';
            
            if (currentUserType === 'student') {
                document.getElementById('aboutLink').style.display = 'block';
                document.getElementById('counselingLink').style.display = 'block';
                document.getElementById('about').style.display = 'block';
                scrollToSection('about');
            } else {
                document.getElementById('adminDashLink').style.display = 'block';
                document.getElementById('adminDash').style.display = 'block';
                scrollToSection('adminDash');
                loadStudentData();
            }
        } else {
            showNotification('Invalid credentials', 'error');
        }
    } catch (error) {
        showNotification('Backend not running! Run START_SERVER.bat', 'error');
    }
}

async function handleSignup(e) {
    e.preventDefault();
    
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirmPassword').value;

    if (password !== confirmPassword) {
        showNotification('Passwords do not match!', 'error');
        return;
    }

    const email = document.getElementById('email').value;
    
    if (!email.endsWith('@gmail.com')) {
        showNotification('Only @gmail.com emails are allowed', 'error');
        return;
    }
    
    const data = {
        username: document.getElementById('username').value,
        email: email,
        first_name: document.getElementById('firstName').value,
        last_name: document.getElementById('lastName').value,
        password: password,
    };

    if (currentUserType === 'student') {
        const phone = document.getElementById('phone').value;
        const otp = document.getElementById('otp').value;
        
        if (!phone || phone.length !== 10 || !/^[0-9]{10}$/.test(phone)) {
            showNotification('Please enter valid 10-digit phone number', 'error');
            return;
        }
        
        if (document.getElementById('otp').style.display !== 'none') {
            if (!otp || otp.length !== 6) {
                showNotification('Please enter valid 6-digit OTP', 'error');
                return;
            }
            
            // Verify OTP
            if (!window.generatedOTP) {
                showNotification('Please request OTP first.', 'error');
                return;
            }
            
            if (Date.now() > window.otpExpiry) {
                showNotification('OTP expired. Please request a new one.', 'error');
                window.generatedOTP = null;
                window.otpExpiry = null;
                return;
            }
            
            if (otp.trim() !== window.generatedOTP) {
                showNotification('Invalid OTP. Please try again.', 'error');
                return;
            }
            
            showNotification('Phone verified successfully!', 'success');
            window.generatedOTP = null;
            window.otpExpiry = null;
        }
        
        data.phone = phone;
        data.otp = otp;
        data.date_of_birth = document.getElementById('dob').value;
        data.gender = document.getElementById('gender').value;
        data.address = 'N/A';
    } else {
        data.department = document.getElementById('department').value;
    }

    try {
        const csrftoken = getCookie('csrftoken');
        const endpoint = currentUserType === 'student' ? '/auth/student/register/' : '/auth/admin/register/';
        const response = await fetch(`${API_URL}${endpoint}`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            showNotification('Account created successfully!', 'success');
            closeModal();
        } else {
            const error = await response.json();
            showNotification(error.message || JSON.stringify(error), 'error');
        }
    } catch (error) {
        showNotification('Backend not running! Run START_SERVER.bat', 'error');
    }
}

function showNotification(message, type, duration = 3000) {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    document.body.appendChild(notification);
    setTimeout(() => notification.remove(), duration);
}

function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    section.scrollIntoView({ behavior: 'smooth' });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

async function sendOTP() {
    const phone = document.getElementById('phone').value;
    
    if (!phone || phone.length !== 10 || !/^[0-9]{10}$/.test(phone)) {
        showNotification('Please enter valid 10-digit phone number', 'error');
        return;
    }
    
    // Generate random 6-digit OTP
    const otp = Math.floor(100000 + Math.random() * 900000).toString();
    window.generatedOTP = otp;
    window.otpExpiry = Date.now() + 600000; // 10 minutes
    
    document.getElementById('otp').style.display = 'block';
    showNotification(`OTP: ${otp} (Valid for 10 minutes)`, 'success', 10000);
}

async function googleLogin() {
    // Check if Firebase is configured
    if (!window.firebaseAuth) {
        showNotification('Firebase not configured. Follow FIREBASE_SETUP.txt (6 minutes)', 'info');
        return;
    }
    
    try {
        const provider = new window.GoogleAuthProvider();
        const result = await window.signInWithPopup(window.firebaseAuth, provider);
        const user = result.user;
        
        // Send to backend to create/login user
        const csrftoken = getCookie('csrftoken');
        const response = await fetch(`${API_URL}/auth/firebase-login/`, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify({
                email: user.email,
                name: user.displayName,
                uid: user.uid,
                photo: user.photoURL
            })
        });
        
        if (response.ok) {
            localStorage.setItem('currentUserEmail', user.email);
            localStorage.setItem('currentUserName', user.displayName);
            showNotification('Google login successful!', 'success');
            closeModal();
            document.getElementById('studentRegLink').style.display = 'none';
            document.getElementById('adminRegLink').style.display = 'none';
            document.getElementById('home').style.display = 'none';
            document.getElementById('features').style.display = 'none';
            document.getElementById('logoutLink').style.display = 'block';
            document.getElementById('aboutLink').style.display = 'block';
            document.getElementById('counselingLink').style.display = 'block';
            document.getElementById('about').style.display = 'block';
            scrollToSection('about');
        } else {
            showNotification('Login failed', 'error');
        }
    } catch (error) {
        console.error('Google login error:', error);
        if (error.code === 'auth/popup-closed-by-user') {
            // User closed popup, don't show error
            return;
        }
        showNotification('Google login failed: ' + error.message, 'error');
    }
}

// Check for OAuth login success on page load
window.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('google_login') === 'success') {
        showNotification('Google login successful!', 'success');
        document.getElementById('studentRegLink').style.display = 'none';
        document.getElementById('adminRegLink').style.display = 'none';
        document.getElementById('home').style.display = 'none';
        document.getElementById('features').style.display = 'none';
        document.getElementById('logoutLink').style.display = 'block';
        document.getElementById('aboutLink').style.display = 'block';
        document.getElementById('counselingLink').style.display = 'block';
        document.getElementById('about').style.display = 'block';
        scrollToSection('about');
        window.history.replaceState({}, document.title, '/');
    }

})



function toggleMenu() {
    const menu = document.getElementById('navMenu');
    const hamburger = document.querySelector('.hamburger');
    menu.classList.toggle('active');
    hamburger.classList.toggle('active');
}

function switchToRegister() {
    closeModal();
    setTimeout(() => {
        showSignup(currentUserType);
    }, 300);
}

function startCounseling() {
    const studentData = JSON.parse(localStorage.getItem('studentData') || '[]');
    const currentUserEmail = localStorage.getItem('currentUserEmail');
    const existingIndex = studentData.findIndex(s => s.email === currentUserEmail);
    
    if (existingIndex === -1) {
        const currentStudent = {
            id: studentData.length + 1,
            name: localStorage.getItem('currentUserName') || 'Student User',
            email: currentUserEmail || 'student@example.com',
            phone: localStorage.getItem('currentUserPhone') || 'N/A',
            colleges: [],
            resultFile: null,
            preferences: [],
            status: 'In Progress',
            timestamp: new Date().toISOString()
        };
        studentData.push(currentStudent);
        localStorage.setItem('studentData', JSON.stringify(studentData));
    }
    
    document.getElementById('about').style.display = 'none';
    document.getElementById('counseling').style.display = 'block';
    scrollToSection('counseling');
}

function logout() {
    document.getElementById('aboutLink').style.display = 'none';
    document.getElementById('counselingLink').style.display = 'none';
    document.getElementById('adminDashLink').style.display = 'none';
    document.getElementById('logoutLink').style.display = 'none';
    document.getElementById('studentRegLink').style.display = 'block';
    document.getElementById('adminRegLink').style.display = 'block';
    document.getElementById('home').style.display = 'flex';
    document.getElementById('features').style.display = 'block';
    document.getElementById('about').style.display = 'none';
    document.getElementById('counseling').style.display = 'none';
    document.getElementById('adminDash').style.display = 'none';
    showNotification('Logged out successfully', 'success');
    scrollToSection('home');
}

function openPaymentModal() {
    if (selectedCollegesList.length === 0) {
        showNotification('Please select at least one college', 'error');
        return;
    }
    
    const file = document.getElementById('resultFile').files[0];
    if (!file) {
        showNotification('Please upload result file', 'error');
        return;
    }
    
    const pref1 = document.getElementById('pref1').value;
    const pref2 = document.getElementById('pref2').value;
    const pref3 = document.getElementById('pref3').value;
    
    if (!pref1 || !pref2 || !pref3) {
        showNotification('Please select all branch preferences', 'error');
        return;
    }
    
    document.getElementById('paymentModal').style.display = 'block';
}

function closePaymentModal() {
    document.getElementById('paymentModal').style.display = 'none';
    document.getElementById('upiSection').style.display = 'none';
    document.getElementById('qrSection').style.display = 'none';
}

function showUPI() {
    document.getElementById('upiSection').style.display = 'block';
    document.getElementById('qrSection').style.display = 'none';
}

function showQR() {
    document.getElementById('qrSection').style.display = 'block';
    document.getElementById('upiSection').style.display = 'none';
}

function confirmUPIPayment() {
    const upiId = document.getElementById('upiId').value;
    if (!upiId) {
        showNotification('Please enter UPI ID or scan QR code', 'error');
        return;
    }
    completePayment();
}

function confirmQRPayment() {
    completePayment();
}

function completePayment() {
    const file = document.getElementById('resultFile').files[0];
    const pref1 = document.getElementById('pref1').value;
    const pref2 = document.getElementById('pref2').value;
    const pref3 = document.getElementById('pref3').value;
    
    const studentData = JSON.parse(localStorage.getItem('studentData') || '[]');
    const currentStudentIndex = studentData.findIndex(s => s.email === localStorage.getItem('currentUserEmail'));
    
    if (currentStudentIndex !== -1) {
        studentData[currentStudentIndex].colleges = selectedCollegesList;
        studentData[currentStudentIndex].resultFile = file.name;
        studentData[currentStudentIndex].preferences = [pref1, pref2, pref3];
        studentData[currentStudentIndex].status = 'Payment Completed';
        studentData[currentStudentIndex].paymentAmount = '₹1,000';
        studentData[currentStudentIndex].paymentDate = new Date().toLocaleString();
        localStorage.setItem('studentData', JSON.stringify(studentData));
    }
    
    closePaymentModal();
    
    selectedCollegesList = [];
    updateSelectedColleges();
    document.getElementById('collegeSearch').value = '';
    document.getElementById('resultFile').value = '';
    document.getElementById('pref1').value = '';
    document.getElementById('pref2').value = '';
    document.getElementById('pref3').value = '';
    
    showNotification('Payment completed! All data uploaded successfully.', 'success');
}

function searchCollege() {
    const input = document.getElementById('collegeSearch').value.toLowerCase();
    const results = document.getElementById('collegeResults');
    
    if (input.length === 0) {
        results.style.display = 'none';
        return;
    }
    
    const filtered = colleges.filter(college => college.toLowerCase().includes(input));
    
    if (filtered.length > 0) {
        results.innerHTML = filtered.map(college => 
            `<div style="padding: 12px; cursor: pointer; border-bottom: 1px solid rgba(255,255,255,0.1);" 
                  onmouseover="this.style.background='rgba(0,212,255,0.2)'" 
                  onmouseout="this.style.background='transparent'" 
                  onclick="selectCollege('${college}')">${college}</div>`
        ).join('');
        results.style.display = 'block';
    } else {
        results.innerHTML = '<div style="padding: 12px; color: rgba(255,255,255,0.5);">No colleges found</div>';
        results.style.display = 'block';
    }
}

function selectCollege(college) {
    if (!selectedCollegesList.includes(college)) {
        selectedCollegesList.push(college);
        updateSelectedColleges();
    }
    document.getElementById('collegeSearch').value = '';
    document.getElementById('collegeResults').style.display = 'none';
}

function updateSelectedColleges() {
    const container = document.getElementById('selectedColleges');
    container.innerHTML = selectedCollegesList.map((college, index) => 
        `<div style="background: rgba(0, 212, 255, 0.2); padding: 8px 15px; border-radius: 20px; display: flex; align-items: center; gap: 10px;">
            <span>${college}</span>
            <span onclick="removeCollege(${index})" style="cursor: pointer; color: var(--text-light); font-weight: bold;">&times;</span>
        </div>`
    ).join('');
}

function removeCollege(index) {
    selectedCollegesList.splice(index, 1);
    updateSelectedColleges();
}

function showAdminDashboard() {
    document.getElementById('about').style.display = 'none';
    document.getElementById('counseling').style.display = 'none';
    document.getElementById('adminDash').style.display = 'block';
    scrollToSection('adminDash');
    loadStudentData();
}

function loadStudentData() {
    const studentData = JSON.parse(localStorage.getItem('studentData') || '[]');
    const tbody = document.getElementById('studentTableBody');
    
    if (studentData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" style="padding: 30px; text-align: center; color: rgba(255, 255, 255, 0.6);">No student data available</td></tr>';
        return;
    }

    tbody.innerHTML = studentData.map(student => `
        <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.1);">
            <td style="padding: 15px;">${student.id}</td>
            <td style="padding: 15px;">${student.name}</td>
            <td style="padding: 15px;">${student.email}</td>
            <td style="padding: 15px;">${student.phone}</td>
            <td style="padding: 15px;">${student.colleges.join(', ') || 'None'}</td>
            <td style="padding: 15px;">${student.resultFile ? `<a href="#" onclick="downloadFile('${student.resultFile}'); return false;" style="color: #28a745; text-decoration: underline;">${student.resultFile}</a>` : '<span style="color: #dc3545;">✗ Not uploaded</span>'}</td>
            <td style="padding: 15px;">${student.preferences.join(', ') || 'None'}</td>
            <td style="padding: 15px;"><span style="background: rgba(0, 212, 255, 0.2); padding: 5px 10px; border-radius: 5px;">${student.status}</span></td>
        </tr>
    `).join('');

    document.getElementById('totalStudents').textContent = studentData.length;
    document.getElementById('totalUploads').textContent = studentData.filter(s => s.resultFile).length;
    document.getElementById('totalColleges').textContent = new Set(studentData.flatMap(s => s.colleges)).size;
    document.getElementById('completedApps').textContent = studentData.filter(s => s.status === 'Completed').length;
}

function exportData() {
    const studentData = JSON.parse(localStorage.getItem('studentData') || '[]');
    if (studentData.length === 0) {
        showNotification('No data to export', 'error');
        return;
    }

    const csv = [
        ['ID', 'Name', 'Email', 'Phone', 'Colleges', 'Result File', 'Preferences', 'Status'],
        ...studentData.map(s => [
            s.id,
            s.name,
            s.email,
            s.phone,
            s.colleges.join('; '),
            s.resultFile ? 'Uploaded' : 'Not uploaded',
            s.preferences.join('; '),
            s.status
        ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'student_data.csv';
    a.click();
    showNotification('Data exported successfully!', 'success');
}

function downloadFile(filename) {
    showNotification('Downloading: ' + filename, 'info');
}

window.addEventListener('scroll', () => {
    const scrolled = window.pageYOffset;
    const maxScroll = document.body.scrollHeight - window.innerHeight;
    const scrollPercent = Math.min(scrolled / maxScroll, 1);
    
    const animation = document.querySelector('.scroll-animation');
    const book = document.querySelector('.book-icon');
    const cap = document.querySelector('.cap-icon');
    
    if (animation && book && cap) {
        const startLeft = 5;
        const endLeft = 85;
        const startTop = 90;
        const endTop = 10;
        
        const left = startLeft + (endLeft - startLeft) * scrollPercent;
        const top = startTop - (startTop - endTop) * scrollPercent;
        
        animation.style.left = `${left}%`;
        animation.style.top = `${top}%`;
        animation.style.bottom = 'auto';
        
        book.style.opacity = 1 - scrollPercent;
        book.style.transform = `translateY(${scrollPercent * 100}px) rotate(${scrollPercent * 45}deg)`;
        
        cap.style.opacity = scrollPercent;
        cap.style.transform = `translateX(-50%) translateY(${-30 + (scrollPercent * 30)}px) rotate(${scrollPercent * -10}deg)`;
    }
});

window.onclick = function(event) {
    if (event.target.className === 'modal') {
        closeModal();
    }
}
