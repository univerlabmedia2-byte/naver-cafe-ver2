const API_URL = 'http://localhost:5000';

let isLoggedIn = false;

// DOM 요소
const loginSection = document.getElementById('login-section');
const postSection = document.getElementById('post-section');
const loginBtn = document.getElementById('login-btn');
const logoutBtn = document.getElementById('logout-btn');
const submitBtn = document.getElementById('submit-btn');
const statusText = document.getElementById('status-text');
const statusDot = document.getElementById('status-dot');
const logContainer = document.getElementById('log-container');

// 로그 추가 함수
function addLog(message, type = 'info') {
    const logItem = document.createElement('p');
    logItem.className = `log-item ${type}`;
    logItem.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    logContainer.appendChild(logItem);
    logContainer.scrollTop = logContainer.scrollHeight;
}

// 로그인 상태 업데이트
function updateLoginStatus(logged) {
    isLoggedIn = logged;

    if (logged) {
        statusText.textContent = '로그인 됨';
        statusDot.classList.add('active');
        loginBtn.style.display = 'none';
        logoutBtn.style.display = 'inline-block';
        postSection.style.display = 'block';

        // 로그인 입력 필드 비활성화
        document.getElementById('user-id').disabled = true;
        document.getElementById('user-password').disabled = true;
    } else {
        statusText.textContent = '로그아웃 상태';
        statusDot.classList.remove('active');
        loginBtn.style.display = 'inline-block';
        logoutBtn.style.display = 'none';
        postSection.style.display = 'none';

        // 로그인 입력 필드 활성화
        document.getElementById('user-id').disabled = false;
        document.getElementById('user-password').disabled = false;
    }
}

// 로그인 버튼 클릭
loginBtn.addEventListener('click', async () => {
    const userId = document.getElementById('user-id').value.trim();
    const password = document.getElementById('user-password').value.trim();

    if (!userId || !password) {
        addLog('아이디와 비밀번호를 입력해주세요.', 'warning');
        return;
    }

    loginBtn.disabled = true;
    loginBtn.textContent = '로그인 중...';
    addLog('로그인을 시도하고 있습니다...', 'info');

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                id: userId,
                password: password
            })
        });

        const data = await response.json();

        if (data.success) {
            addLog(data.message, 'success');
            updateLoginStatus(true);
        } else {
            addLog(data.message, 'error');
        }
    } catch (error) {
        addLog(`로그인 오류: ${error.message}`, 'error');
    } finally {
        loginBtn.disabled = false;
        loginBtn.textContent = '로그인';
    }
});

// 로그아웃 버튼 클릭
logoutBtn.addEventListener('click', async () => {
    logoutBtn.disabled = true;
    addLog('로그아웃을 시도하고 있습니다...', 'info');

    try {
        const response = await fetch(`${API_URL}/logout`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            addLog(data.message, 'success');
            updateLoginStatus(false);

            // 폼 초기화
            document.getElementById('user-password').value = '';
        } else {
            addLog(data.message, 'error');
        }
    } catch (error) {
        addLog(`로그아웃 오류: ${error.message}`, 'error');
    } finally {
        logoutBtn.disabled = false;
    }
});

// 게시글 작성 버튼 클릭
submitBtn.addEventListener('click', async () => {
    const cafeUrl = document.getElementById('cafe-url').value.trim();
    const title = document.getElementById('post-title').value.trim();
    const content = document.getElementById('post-content').value.trim();
    const imagePath = document.getElementById('image-path').value.trim();
    const location = document.getElementById('location').value.trim();

    if (!cafeUrl || !title || !content) {
        addLog('카페 URL, 제목, 본문은 필수 항목입니다.', 'warning');
        return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = '작성 중...';
    addLog('게시글 작성을 시작합니다...', 'info');

    try {
        const response = await fetch(`${API_URL}/post`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                cafe_url: cafeUrl,
                title: title,
                content: content,
                image_path: imagePath || null,
                location: location || null
            })
        });

        const data = await response.json();

        if (data.success) {
            addLog(data.message, 'success');

            // 폼 초기화 (URL은 유지)
            document.getElementById('post-title').value = '';
            document.getElementById('post-content').value = '';
            document.getElementById('image-path').value = '';
            document.getElementById('location').value = '';
        } else {
            addLog(data.message, 'error');
        }
    } catch (error) {
        addLog(`게시글 작성 오류: ${error.message}`, 'error');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = '게시글 임시저장';
    }
});

// 상태 확인 (앱 시작 시)
async function checkStatus() {
    try {
        const response = await fetch(`${API_URL}/status`);
        const data = await response.json();
        updateLoginStatus(data.logged_in);
    } catch (error) {
        addLog('서버 연결 대기 중...', 'info');
        // 서버가 시작될 때까지 재시도
        setTimeout(checkStatus, 2000);
    }
}

// 앱 시작 시 상태 확인
setTimeout(checkStatus, 1000);

// Enter 키 처리
document.getElementById('user-password').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        loginBtn.click();
    }
});

document.getElementById('location').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        submitBtn.click();
    }
});
