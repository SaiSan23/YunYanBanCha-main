// header-auth.js

document.addEventListener('DOMContentLoaded', function () {
    const authBtn = document.getElementById('authButton');
    const authText = document.getElementById('authText');

    if (!authBtn || !authText) return;

    if (typeof checkLoginStatus === 'function' && checkLoginStatus()) {
        // ✅ 已登入狀態：顯示登出，點擊跳出確認視窗
        authText.textContent = '登出';
        authBtn.addEventListener('click', function (e) {
            e.preventDefault();
            const popup = document.getElementById('logout-popup');
            if (popup) popup.style.display = 'block';
        });
    } else {
        // ✅ 未登入狀態：點擊跳轉登入頁
        authText.textContent = '登入';
        authBtn.addEventListener('click', function (e) {
            e.preventDefault();
            window.location.href = 'login.html';
        });
    }
});

// 登出確認動作（供 popup 使用）
function confirmLogout() {
    if (typeof AuthManager !== 'undefined' && typeof AuthManager.logout === 'function') {
        AuthManager.logout();
        closePopup('logout-popup');
        window.location.reload();
    } else {
        alert('AuthManager 無法使用，請檢查是否有正確載入 auth.js');
    }
}
