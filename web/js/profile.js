document.addEventListener('DOMContentLoaded', async function () {
    const userId = localStorage.getItem('user_id');
    loadCompletedMissions(userId);

    if (!AuthManager.isLoggedIn()) {
        window.location.href = 'login.html';
        return;
    }
    try {
        const userData = await getUserProfile();
        displayUserData(userData);
        loadQuizHistory(userData); // 載入測驗歷史
    } catch (err) {
        console.error('載入用戶資料失敗', err);
    }

    document.getElementById("coupons-tab").addEventListener("click", () => {
        loadUsedCoupons(localStorage.getItem("user_id"));
    });

    document.getElementById('logout-button').addEventListener('click', function (e) {
        e.preventDefault();
        AuthManager.logout();
    });

    document.getElementById('logout-button').addEventListener('click', function (e) {
        e.preventDefault();
        AuthManager.logout();
    });

    document.getElementById('changePasswordForm')?.addEventListener('submit', function (e) {
        e.preventDefault();
        changePassword();
    });

    document.getElementById('updateProfileForm')?.addEventListener('submit', function (e) {
        e.preventDefault();
        updateProfile();
    });

    document.getElementById('deleteAccountBtn')?.addEventListener('click', function () {
        const deleteModal = new bootstrap.Modal(document.getElementById('deleteAccountModal'));
        deleteModal.show();
    });

    document.getElementById('confirmDeleteBtn')?.addEventListener('click', function () {
        deleteAccount();
    });
});

// 獲取用戶資料
async function getUserProfile() {
    const userId = localStorage.getItem('user_id');
    const username = localStorage.getItem('username');
    const email = localStorage.getItem('email');

    if (!userId && !username && !email) {
        window.location.href = 'login.html';
        return;
    }

    const url = `http://localhost:5001/api/questionResponses/history/${userId}`;
    const response = await fetch(url, { method: 'GET' });
    if (!response.ok) {
        throw new Error('伺服器錯誤: ' + response.status);
    }
    const history = await response.json();
    const nowTeaName = history.history?.[0]?.name || '無';

    // 合併 localStorage 資料
    return {
        ...history,
        username,
        email,
        nowTeaName
    };
}


function displayUserData(userData) {
    // 1. 更新 localStorage
    localStorage.setItem('nowTeaName', userData.nowTeaName || '');

    // 2. 每次切換使用者資料時立即刷新導覽列頭像
    if (typeof updateNavAvatar === 'function') updateNavAvatar();

    document.getElementById('username').innerText = userData.username;
    document.getElementById('email').innerText = userData.email;
    document.getElementById('teaPersonalityBadge').innerText = userData.nowTeaName || '無';

    // 控制頭像顯示
    const persona = userData.nowTeaName;
    const avatarImg = document.getElementById('teaAvatarImg');
    const avatarIcon = document.getElementById('defaultAvatarIcon');

    if (TEA_PERSONA_IMAGES[persona]) {
        avatarImg.src = TEA_PERSONA_IMAGES[persona];
        avatarImg.style.display = 'block';
        avatarIcon.style.display = 'none';
    } else {
        // ***重要！這裡要 reset***
        avatarImg.src = ""; // 清空src，防止壞圖
        avatarImg.style.display = 'none';
        avatarIcon.style.display = 'block';
    }
}

async function loadQuizHistory(userData) {
    try {
        const quizHistory = userData.history;

        const historyContainer = document.getElementById('quizHistoryList');

        if (!Array.isArray(quizHistory) || quizHistory.length === 0) {
            historyContainer.innerHTML = '<p class="text-center py-4">尚無測驗記錄</p>';
            return;
        }

        historyContainer.innerHTML = quizHistory.map(quiz => {
            // 格式化日期
            const date = new Date(quiz.submitted_at);
            const formattedDate = date.toISOString().slice(0, 10); // 只取 yyyy-mm-dd

            return `
            <div class="quiz-history-item">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h5>${quiz.category_name}：${quiz.name}</h5>
                        <p class="text-muted mb-0">完成日期: ${formattedDate}</p>
                    </div>
                </div>
            </div>
        `;
        }).join('');
    } catch (error) {
        document.getElementById('quizHistoryList').innerHTML = '<p class="text-center py-4 text-danger">載入測驗歷史失敗</p>';
        console.error('Error loading quiz history:', error);
    }
}


async function loadCompletedMissions(userId) {
    const container = document.getElementById('missionList');

    if (!userId) {
        container.innerHTML = '<p class="text-danger">找不到使用者資訊，請重新登入。</p>';
        return;
    }

    try {
        const res = await fetch(`http://localhost:5003/missions/${userId}`);
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);

        const result = await res.json();
        const completedMissions = result.missions?.filter(m => m.is_completed) || [];

        if (completedMissions.length === 0) {
            container.innerHTML = '<p class="text-center py-4">尚無已完成任務</p>';
            return;
        }

        container.innerHTML = completedMissions.map((mission, index) => {

            const date = mission.trigger_time
                ? new Date(mission.trigger_time).toISOString().slice(0, 10)
                : '未知日期';

            return `
                <div class="task-item completed">
                    
                    <span class="task-title">已完成</span>
                    <span class="task-desc">${mission.title}</span>
                    <span class="task-time text-muted" style="margin-left: auto;">完成時間：${date}</span>
                </div>
            `;
        }).join('');
    } catch (err) {
        console.error('🚨 載入任務紀錄失敗:', err);
        container.innerHTML = '<p class="text-danger">任務資料載入失敗，請稍後再試。</p>';
    }
}

async function loadUsedCoupons(userId) {
    const container = document.getElementById('couponList');

    if (!userId) {
        container.innerHTML = '<p class="text-danger">找不到使用者資訊，請重新登入。</p>';
        return;
    }

    try {
        const res = await fetch(`http://localhost:5005/coupons/${userId}`);
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);

        const result = await res.json();
        // 只抓已使用的特殊優惠券
        const usedCoupons = result.coupons?.filter(c => c.type === '特殊' && c.status === 'used') || [];

        if (usedCoupons.length === 0) {
            container.innerHTML = '<p class="text-center py-4">尚無已使用的優惠券</p>';
            return;
        }

        container.innerHTML = usedCoupons.map((coupon, index) => {
            const usedDate = coupon.used_at
                ? new Date(coupon.used_at).toISOString().slice(0, 10)
                : '未知時間';

            return `
                <div class="task-item completed">
                    <span class="task-title">已使用</span>
                    <span class="task-desc">${coupon.description}（代碼：<strong>${coupon.code}</strong>）</span>
                    <span class="task-time text-muted" style="margin-left: auto;">使用時間：${usedDate}</span>
                </div>
            `;
        }).join('');

    } catch (err) {
        console.error('🚨 載入優惠券紀錄失敗:', err);
        container.innerHTML = '<p class="text-center py-4">尚無已使用的優惠券</p>';
    }
}

// 密碼更改
async function changePassword() {
    const currentPassword = document.getElementById('currentPassword').value;
    const newPassword = document.getElementById('newPassword').value;
    const confirmNewPassword = document.getElementById('confirmNewPassword').value;

    if (!currentPassword || !newPassword || !confirmNewPassword) {
        TeaUtils.showAlert('請填寫所有密碼欄位', 'warning');
        return;
    }

    if (newPassword !== confirmNewPassword) {
        TeaUtils.showAlert('新密碼與確認密碼不匹配', 'warning');
        return;
    }

    if (!TeaUtils.validatePassword(newPassword)) {
        TeaUtils.showAlert('新密碼不符合安全要求', 'warning');
        return;
    }

    try {
        const userId = localStorage.getItem('user_id');
        const token = localStorage.getItem('token');

        const response = await fetch('http://localhost:5001/api/auth/change-password', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                user_id: userId,
                current_password: currentPassword,
                new_password: newPassword
            })
        });

        const data = await response.json();

        if (response.ok) {
            document.getElementById('changePasswordForm').reset();
            TeaUtils.showAlert('密碼已成功更改', 'success');
        } else {
            TeaUtils.showAlert(data.error || '更改密碼失敗', 'error');
        }
    } catch (error) {
        TeaUtils.showAlert('更改密碼失敗：' + error.message, 'error');
    }
}

async function updateProfile() {
    const username = document.getElementById('updateUsername').value;
    const email = document.getElementById('updateEmail').value;

    if (!username || !email) {
        TeaUtils.showAlert('請填寫所有必填欄位', 'warning');
        return;
    }

    if (!TeaUtils.validateEmail(email)) {
        TeaUtils.showAlert('請輸入有效的電子郵件地址', 'warning');
        return;
    }

    try {
        const userId = localStorage.getItem('user_id');
        const token = localStorage.getItem('token');

        const response = await fetch('http://localhost:5001/api/auth/update-profile', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                user_id: userId,
                username: username,
                email: email
            })
        });

        const data = await response.json();

        if (response.ok) {
            // 更新頁面顯示和本地存儲
            document.getElementById('username').textContent = username;
            document.getElementById('email').textContent = email;
            localStorage.setItem('username', username);
            localStorage.setItem('email', email);
            
            TeaUtils.showAlert('個人資料已成功更新', 'success');
        } else {
            TeaUtils.showAlert(data.error || '更新個人資料失敗', 'error');
        }
    } catch (error) {
        TeaUtils.showAlert('更新個人資料失敗：' + error.message, 'error');
    }
}

async function deleteAccount() {
    const password = document.getElementById('deleteConfirmPassword').value;

    if (!password) {
        TeaUtils.showAlert('請輸入密碼以確認刪除', 'warning');
        return;
    }

    try {
        const userId = localStorage.getItem('user_id');
        const token = localStorage.getItem('token');

        const response = await fetch('http://localhost:5001/api/auth/delete-account', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                user_id: userId,
                password: password
            })
        });

        const data = await response.json();

        if (response.ok) {
            TeaUtils.showAlert('帳號已成功刪除', 'success');
            // 登出並重定向到首頁
            setTimeout(() => {
                AuthManager.logout();
                window.location.href = 'index.html';
            }, 2000);
        } else {
            TeaUtils.showAlert(data.error || '刪除帳號失敗', 'error');
        }
    } catch (error) {
        TeaUtils.showAlert('刪除帳號失敗：' + error.message, 'error');
    }
}
