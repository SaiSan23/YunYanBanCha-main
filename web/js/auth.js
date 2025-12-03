const FORCE_LOGIN = false; // ← 改成 true 就會一律視為已登入，false的話正常判斷
// ===== 茶型人格對應頭像圖 =====
const TEA_PERSONA_IMAGES = {
    "凍頂型": "/images/dongding.png",
    "金萱型": "/images/jinxuan.png",
    "阿薩姆型": "/images/assam.png",
    "紅玉型": "/images/ruby.png",
    "蜜香型": "/images/honeyblack.png"
};

function handleRegister(e) {
    e.preventDefault();

    const username = document.getElementById('registerUsername').value;
    const password = document.getElementById('registerPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    const email = document.getElementById('registerEmail').value;
    const messageElement = document.getElementById('registerMessage');

    // 密碼格式驗證
    const isValidPassword =
        password.length >= 8 &&
        /[a-zA-Z]/.test(password) &&
        /\d/.test(password);

    if (!isValidPassword) {
        messageElement.className = 'error';
        messageElement.innerText = '密碼格式錯誤：需至少8字元，包含字母與數字';
        return;
    }

    // 確認密碼是否一致
    if (password !== confirmPassword) {
        messageElement.className = 'error';
        messageElement.innerText = '密碼與確認密碼不一致，請重新輸入';
        return;
    }

    fetch('http://localhost:5001/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password, email })
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                messageElement.className = 'error';
                messageElement.innerText = data.error;
            } else {
                messageElement.className = 'success';
                messageElement.innerText = data.message || '註冊成功！請登入';
                document.getElementById('registerForm').reset();
                setTimeout(() => window.location.href = 'login.html', 2000);
            }
        })
        .catch(error => {
            messageElement.className = 'error';
            messageElement.innerText = '註冊失敗：' + error.message;
        });
}



// 登入表單提交處理
function handleLogin(e) {
    e.preventDefault();

    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;

    fetch('http://localhost:5001/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
    })
        .then(response => response.json())
        .then(data => {
            const messageElement = document.getElementById('loginMessage');
            if (data.error) {
                messageElement.className = 'error';
                messageElement.innerText = data.error;
            } else {
                messageElement.className = 'success';
                messageElement.innerText = data.message || '登入成功！';

                localStorage.setItem('token', data.token);
                localStorage.setItem('username', data.username);
                localStorage.setItem('user_id', data.user_id);
                localStorage.setItem('email', data.email);

                if (document.getElementById('loginForm')) {
                    document.getElementById('loginForm').classList.add('hidden');
                }
                if (document.getElementById('userInfoSection')) {
                    document.getElementById('userInfoSection').classList.remove('hidden');
                    document.getElementById('usernameDisplay').innerText = data.username;
                }

                document.getElementById('loginForm').reset();

                const survey = localStorage.getItem('tempSurveyData');
                setTimeout(() => {
                    window.location.href = survey ? 'survey.html' : 'index.html';
                }, 1000);
            }
        })
        .catch(error => {
            document.getElementById('loginMessage').className = 'error';
            document.getElementById('loginMessage').innerText = '登入失敗：' + error.message;
        });
}

// 登出按鈕處理
function handleLogout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user_id');
    localStorage.removeItem('username');
    localStorage.removeItem('email');
    window.location.href = 'login.html';
}

// 檢查用戶登入狀態
function checkLoginStatus() {
    if (FORCE_LOGIN) {
        updateNavigation(true);
        return true;
    }
    const token = localStorage.getItem('token');
    const username = localStorage.getItem('username');

    updateNavigation(!!token);

    if (token && username) {
        fetch('http://localhost:5001/api/auth/verify-token', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ token })
        })
            .then(response => response.json())
            .then(data => {
                if (!data.valid) {
                    localStorage.removeItem('token');
                    localStorage.removeItem('user_id');
                    localStorage.removeItem('username');
                    localStorage.removeItem('email');
                    updateNavigation(false);
                }
            })
            .catch(() => {
                localStorage.removeItem('token');
                localStorage.removeItem('user_id');
                localStorage.removeItem('username');
                localStorage.removeItem('email');
                updateNavigation(false);
            });
    }

    return !!token;
}

function updateNavigation(isLoggedIn) {
    const navElement = document.querySelector('.nav-links');
    if (!navElement) return;

    // 取得目前頁面的檔名（不含 query string）
    const currentPage = window.location.pathname.split('/').pop();

    // 判斷是否為目前頁面的輔助函式
    const isActive = (filename) => currentPage === filename ? 'active' : '';

    let html = `
        <li class="nav-item"><a class="nav-link ${isActive('index.html')}" href="index.html">首頁</a></li>
        <li class="nav-item"><a class="nav-link ${isActive('survey.html')}" href="survey.html">茶型人格問卷</a></li>
    `;

    if (isLoggedIn) {
        html += `
            <li class="nav-item dropdown">
                <a class="nav-link dropdown-toggle d-flex align-items-center" href="#" id="userDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                    <span class="avatar-sm" id="navAvatarBox" style="position:relative;overflow:hidden;">
                        <img id="navAvatarImg" src="" alt="茶型頭像" style="width:100%;height:100%;object-fit:cover;display:none;">
                        <i class="bi bi-person" id="navDefaultAvatarIcon"></i>
                    </span>
                </a>
                <ul class="dropdown-menu dropdown-menu-end" aria-labelledby="userDropdown">
                    <li><a class="dropdown-item" href="profile.html">個人頁面</a></li>
                    <li><a class="dropdown-item" href="#" id="logoutLink">登出</a></li>
                </ul>
            </li>
        `;
    } else {
        html += `
            <li class="nav-item"><a class="nav-link ${isActive('login.html')}" href="login.html">登入</a></li>
            <li class="nav-item"><a class="nav-link ${isActive('register.html')}" href="register.html">註冊</a></li>
        `;
    }

    navElement.innerHTML = html;

    const logoutLink = document.getElementById('logoutLink');
    if (logoutLink) {
        logoutLink.addEventListener('click', function (e) {
            e.preventDefault();
            handleLogout();
        });
    }

    // ⭐️ 插入導覽列頭像切換功能！
    updateNavAvatar();
}

function updateNavAvatar() {
    const persona = localStorage.getItem('nowTeaName');
    const navAvatarImg = document.getElementById('navAvatarImg');
    const navAvatarIcon = document.getElementById('navDefaultAvatarIcon');

    if (navAvatarImg && navAvatarIcon) {
        if (persona && TEA_PERSONA_IMAGES[persona]) {
            navAvatarImg.src = TEA_PERSONA_IMAGES[persona];
            navAvatarImg.style.display = 'block';
            navAvatarIcon.style.display = 'none';
        } else {
            navAvatarImg.src = "";
            navAvatarImg.style.display = 'none';
            navAvatarIcon.style.display = 'block';
        }
    }
}

// 即時檢查密碼條件
function setupPasswordValidation() {
    const passwordInput = document.getElementById('registerPassword');
    const requirements = document.querySelectorAll('.password-requirements li');

    if (!passwordInput || requirements.length < 3) return;

    passwordInput.addEventListener('input', () => {
        const value = passwordInput.value;

        // 至少 8 字
        value.length >= 8
            ? requirements[0].classList.add('valid')
            : requirements[0].classList.remove('valid');

        // 至少 1 字母
        /[a-zA-Z]/.test(value)
            ? requirements[1].classList.add('valid')
            : requirements[1].classList.remove('valid');

        // 至少 1 數字
        /\d/.test(value)
            ? requirements[2].classList.add('valid')
            : requirements[2].classList.remove('valid');
    });
}

// 頁面加載時初始化
document.addEventListener('DOMContentLoaded', function () {
    const isLoggedIn = checkLoginStatus();

    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
        setupPasswordValidation(); // 啟用密碼條件監聽
    }

    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }

    const logoutButton = document.getElementById('logoutButton');
    if (logoutButton) {
        logoutButton.addEventListener('click', handleLogout);
    }

    const userInfoSection = document.getElementById('userInfoSection');
    const loginRegisterForms = document.getElementById('loginRegisterForms');

    if (isLoggedIn && userInfoSection && loginRegisterForms) {
        loginRegisterForms.classList.add('hidden');
        userInfoSection.classList.remove('hidden');
        const username = localStorage.getItem('username');
        const email = localStorage.getItem('email');
        if (document.getElementById('emailDisplay')) {
            document.getElementById('emailDisplay').innerText = email;
        }
        if (document.getElementById('usernameDisplay')) {
            document.getElementById('usernameDisplay').innerText = username;
        }
    }
});

const AuthManager = {
    logout: handleLogout,
    isLoggedIn: checkLoginStatus,
};
window.AuthManager = AuthManager;

// 密碼顯示切換
document.querySelectorAll('.toggle-password-icon').forEach(icon => {
    icon.addEventListener('click', function () {
        const inputId = this.getAttribute('data-target');
        const input = document.getElementById(inputId);

        if (input.type === 'password') {
            input.type = 'text';
            this.classList.remove('bi-eye-slash');
            this.classList.add('bi-eye');
        } else {
            input.type = 'password';
            this.classList.remove('bi-eye');
            this.classList.add('bi-eye-slash');
        }
    });
});

// 工具函數
const TeaUtils = {
    showAlert: function(message, type) {
        // 使用 SweetAlert2 顯示提示訊息
        Swal.fire({
            title: type === 'success' ? '成功' : type === 'warning' ? '警告' : '錯誤',
            text: message,
            icon: type, // 'success', 'warning', 'error', 'info'
            confirmButtonText: '確定'
        });
    },
    validatePassword: function(password) {
        // 密碼格式驗證：至少8字元，包含字母與數字
        return password.length >= 8 && /[a-zA-Z]/.test(password) && /\d/.test(password);
    },
    validateEmail: function(email) {
        // 電子郵件格式驗證
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }
};