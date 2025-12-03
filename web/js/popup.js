// 開啟任務視窗
function openMissionModal() {
    document.getElementById("popup-modal-task").style.display = 'block';
}

// 關閉任務視窗
function closeMissionModal() {
    document.getElementById("popup-modal-task").style.display = 'none';
}

// 開啟圖片上傳彈窗
function openUploadPopup(userId, missionId) {
    document.getElementById('cameraUploadBtn').onclick = function() {
        updateCameraMissions(userId, missionId);
        closePopup('upload-popup');
    };
    document.getElementById('upload-popup').style.display = 'block';
}

// 開啟優惠券 QR 彈窗
function openCouponPopup(user, coupon) {
    fetchUserMissionCoupons(user,coupon);
    document.getElementById('coupon-popup').style.display = 'block';
}

// 關閉指定 ID 的彈窗
function closePopup(id) {
    const modal = document.getElementById(id);
    if (modal) modal.style.display = 'none';
}

// 任務完成後效果：灰掉 + 移到最後
function markTaskCompleted(button) {
    const taskItem = button.closest('.task-item');
    if (!taskItem) return;

    taskItem.classList.add('completed');
    button.textContent = '已完成';

    // 移動到任務清單最後
    const parent = taskItem.parentElement;
    parent.removeChild(taskItem);
    parent.appendChild(taskItem);
}



// ⚠️ 取得未任務資料並插入到 modal 中
async function fetchUserMissions() {
    const userId = localStorage.getItem('user_id');
    const token = localStorage.getItem('token');
    const modalContent = document.getElementById("modalMissionContent");

    if (!userId || !token) {
        modalContent.innerHTML = '<p style="color:red;">請先登入查看任務。</p>';
        return;
    }

    try {
        const res = await fetch(`http://localhost:5003/missions/${userId}`);

        if (res.status === 404) {
            modalContent.innerHTML = '<p>尚未完成茶型測驗，<a href="survey.html">點我前往</a></p>';
            return;
        }

        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);

        const result = await res.json();

        // ✅ 篩選只顯示未完成任務
        const pendingMissions = result.missions?.filter(m => !m.is_completed) || [];

        if (pendingMissions.length > 0) {
            modalContent.innerHTML = '';
            pendingMissions.forEach((mission, index) => {
                console.log('🔍 任務資料:', mission);
                const buttonClass = mission.type === '拍照' ? 'btn-photo' : 'btn-coupon';

                const buttonText = mission.type === '拍照' ? '儲存圖片' : '領取優惠';

                const buttonAction = mission.type === '拍照'
                    ? `openUploadPopup('${userId}','${mission.mission_id}'); markTaskCompleted(this)`
                    : `openCouponPopup('${userId}','${mission.mission_id}'); markTaskCompleted(this)`;

                // 先判斷 icon 用哪個
                let iconHTML = '<i class="bi bi-question-circle" style="font-size: 1.5rem; color: #ccc; margin-right: 0.5rem;"></i>';
                if (mission.coupon === null) {
                    // 沒有 coupon 就是拍照任務
                    iconHTML = '<i class="bi bi-camera" style="font-size: 1.5rem; color: #96B381; margin-right: 0.5rem;"></i>';
                } else {
                    // 有 coupon 就是優惠任務
                    iconHTML = '<i class="bi bi-cup-straw" style="font-size: 1.5rem; color: #967259; margin-right: 0.5rem;"></i>';
                }
                // 再組任務 HTML
                const taskHTML = `
                    <div class="task-item">
                        ${iconHTML}
                        <span class="task-title">任務 ${index + 1}：</span>
                        <span class="task-desc">${mission.title}</span>
                        <button class="task-action-btn ${buttonClass}" onclick="${buttonAction}">${buttonText}</button>
                    </div>
                `;
                modalContent.insertAdjacentHTML('beforeend', taskHTML);
            });
        } else {
            modalContent.innerHTML = '<p>你目前沒有任何任務喔！</p>';
        }

    } catch (err) {
        console.error("🚨 任務查詢錯誤：", err);
        modalContent.innerHTML = '<p style="color:red;">任務載入失敗，請稍後再試。</p>';
    }
}

async function updateCameraMissions(userId,missionId) {
    try {
        const cameraRes = await fetch(`http://localhost:5003/missions/camera/${userId}/${missionId}`);
        const data = await cameraRes.json();

        if (cameraRes.ok) {
            TeaUtils.showAlert('打卡任務成功！', 'success');
        } else {
            TeaUtils.showAlert(data.error || '打卡任務失敗', 'error');
        }
    } catch (err) {
        TeaUtils.showAlert('失敗' + error.message, 'error');
    }
}

// ⚠️ 查詢使用者的任務優惠券
async function fetchUserMissionCoupons(userId,missionId) {
    try {
        const couponRes = await fetch(`http://localhost:5003/missions/coupon/${userId}/${missionId}`);
        const couponData = await couponRes.json();

        let couponQRCode = 'http://www.funcode-tech.com/Encoder_Service/img.aspx?custid=1&username=public&codetype=QR&EClevel=0&data=';
        couponQRCode += `http://localhost:8080/use-coupon.html?user_id=${userId}%26mission_id=${missionId}`;

        const sDate = new Date(couponData.coupon_start);
        const formattedSDate = sDate.toISOString().slice(0, 10); // 只取 yyyy-mm-dd
        const eDate = new Date(couponData.coupon_end);
        const formattedEDate = eDate.toISOString().slice(0, 10); // 只取 yyyy-mm-dd

        document.getElementById("couponShop").textContent = couponData.coupon_shop;
        document.getElementById("couponDescription").textContent = couponData.coupon_description
        // 設定 QR Code 圖片的來源網址
        const qrCodeImg = document.getElementById("couponQRCode");
        if (qrCodeImg) {
            qrCodeImg.src = couponQRCode;
        }
        document.getElementById("couponStart").textContent = formattedSDate;
        document.getElementById("couponEnd").textContent = formattedEDate;

    } catch (err) {
        console.error("🚨 優惠券查詢失敗", err);
    }
}

// ⚠️ 查詢使用者的優惠券
async function fetchUserCoupons() {
    const userId = localStorage.getItem('user_id');
    const token = localStorage.getItem('token');
    const content = document.getElementById("couponContent");

    if (!userId || !token) {
        content.innerHTML = `<p style="color:red;">請先登入查看優惠券。</p>`;
        return;
    }

    content.innerHTML = '載入中...';

    try {
        const res = await fetch(`http://localhost:5005/coupons/${userId}`);
        const data = await res.json();

        if (res.status === 404 || !data.coupons || data.coupons.length === 0) {
            content.innerHTML = `<p>你目前沒有任何優惠券，快去做任務吧！</p>`;
            return;
        }

        // ✅ 篩選未使用的特殊優惠券
        const unusedSpecialCoupons = data.coupons.filter(coupon =>
            coupon.status === 'unused' && coupon.type === '特殊'
        );

        if (unusedSpecialCoupons.length === 0) {
            content.innerHTML = `<p>你目前沒有可以使用的優惠券唷！</p>`;
            return;
        }

        // 樣式
        let html = '';
        unusedSpecialCoupons.forEach((coupon, index) => {
            html += `
                <div class="task-item">
                    
                    <span class="task-title"><strong>${coupon.code}</strong> 優惠券 ${index + 1}：</span>
                    <span class="task-desc">${coupon.description}</span>
                   <button class="task-action-btn btn-coupon" onclick="showSpecialCouponQRCode(${userId}, ${coupon.coupon_id}, '${coupon.code}')">立即使用</button>

                </div>
            `;
        });

        content.innerHTML = html;

    } catch (err) {
        console.error("🚨 優惠券查詢失敗", err);
        content.innerHTML = `<p style="color:red;">查詢失敗，請稍後再試。</p>`;
    }
}

function showSpecialCouponQRCode(userId, couponId, couponCode) {
    const popup = document.getElementById('special-coupon-popup');
    const qrImg = document.getElementById('specialCouponQRCode');
    const codeDisplay = document.getElementById('specialCouponCode');

    // 設定顯示文字
    codeDisplay.textContent = couponCode;

    // 建立 QRCode URL
    const targetUrl = `http://localhost:8080/use-coupon.html?user_id=${userId}&coupon_id=${couponId}`;

    // 生成 QRCode 圖片 (你使用的是 funcode-tech 服務)
    const encodedQR = `http://www.funcode-tech.com/Encoder_Service/img.aspx?custid=1&username=public&codetype=QR&EClevel=0&data=${targetUrl}`;
    qrImg.src = encodedQR;

    // 顯示彈窗
    popup.style.display = 'block';
}



// ✅ popup 初始化
document.addEventListener("DOMContentLoaded", () => {
    const modals = {
        task: document.getElementById("popup-modal-task"),
        coupon: document.getElementById("popup-modal-coupon"),
        upload: document.getElementById("upload-popup"),
        qr: document.getElementById("coupon-popup"),
        weather: document.getElementById("popup-modal-weather")
    };

    document.querySelectorAll(".task-button[data-popup]").forEach(btn => {
        btn.addEventListener("click", () => {
            if (!checkLoginStatus || !checkLoginStatus()) {
                alert('請先登入才能查看此內容');
                window.location.href = 'login.html';
                return;
            }

            const popupName = btn.getAttribute("data-popup");

            if (popupName === "任務列表") {
                modals.task.querySelector("h3").textContent = popupName;
                modals.task.style.display = "block";
                fetchUserMissions();
            } else if (popupName === "獎卷列表") {
                modals.coupon.querySelector("h3").textContent = "優惠券列表";
                modals.coupon.style.display = "block";
                fetchUserCoupons();
            } else if (popupName === "天氣預報") {
                modals.weather.querySelector("h3").textContent = popupName;
                modals.weather.style.display = "block";
                const selected = localStorage.getItem('selectedLocation') || '鹿谷鄉';
                changeLocation(selected);
            }
        });
    });

    document.querySelectorAll(".close-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const modal = btn.closest(".modal");
            if (modal) modal.style.display = "none";
        });
    });

    window.addEventListener("click", (e) => {
        document.querySelectorAll(".modal").forEach(modal => {
            if (e.target === modal) modal.style.display = "none";
        });
    });

    // 若是因為有做過測驗，而從 survey.html 進來的，則開啟任務視窗
    if (localStorage.getItem('openMissionOnIndex') === 'true') {
        openMissionModal();
        fetchUserMissions();
        localStorage.removeItem('openMissionOnIndex');  // 用完就刪掉，避免下次一直彈
    }
});

// ✅ 登出
function confirmLogout() {
    AuthManager.logout();
    closePopup('logout-popup');
    window.location.reload();
}