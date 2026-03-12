# 네이버 카페 자동화 도구

네이버 카페에 자동으로 게시글을 작성하는 Electron 기반 데스크톱 애플리케이션입니다.

## 주요 기능

- 🔐 네이버 로그인 자동화
- ✏️ 게시글 제목 및 본문 작성
- 🖼️ 이미지 업로드
- 📍 장소 추가
- 💾 임시저장 기능

## 설치 방법

### 1. Python 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. Node.js 의존성 설치

```bash
npm install
```

### 3. ChromeDriver 설치

Selenium을 사용하기 위해 ChromeDriver가 필요합니다.
- Chrome 브라우저 버전에 맞는 ChromeDriver를 다운로드하세요.
- [ChromeDriver 다운로드](https://chromedriver.chromium.org/downloads)

## 실행 방법

```bash
npm start
```

## 사용 방법

1. **로그인**
   - 네이버 아이디와 비밀번호를 입력하고 로그인 버튼을 클릭합니다.
   - 로그인이 완료되면 상태가 '로그인 됨'으로 변경됩니다.

2. **게시글 작성**
   - 카페 게시판 URL을 입력합니다.
   - 제목과 본문을 입력합니다.
   - (선택) 이미지 파일 경로를 입력합니다.
   - (선택) 장소 정보를 입력합니다.
   - '게시글 임시저장' 버튼을 클릭합니다.

3. **로그아웃**
   - 작업이 완료되면 로그아웃 버튼을 클릭하여 브라우저를 종료합니다.

## 주의사항

- 네이버 카페 정책을 준수하여 사용하세요.
- 과도한 자동화는 계정 정지의 원인이 될 수 있습니다.
- 이미지 경로는 절대 경로로 입력해야 합니다.
- 카페 게시판 URL은 iframe을 사용하는 카페 게시판 링크여야 합니다.

## 기술 스택

- **Frontend**: Electron, HTML, CSS, JavaScript
- **Backend**: Python, Flask
- **Automation**: Selenium WebDriver

## 빌드 방법

실행 파일로 빌드하려면:

```bash
npm run build
```

## 라이선스

이 프로젝트는 개인 사용 목적으로 제작되었습니다.
