from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
import pyperclip
import pyautogui
import threading
import webbrowser
import os

app = Flask(__name__)
CORS(app)

# AI 생성 함수
def generate_content_with_ai(api_key, keyword, content_type):
    """Gemini API를 사용하여 제목과 콘텐츠 생성"""
    try:
        from google import genai

        client = genai.Client(api_key=api_key)

        # 콘텐츠 타입에 따른 프롬프트 생성
        prompts = {
            "review": f"""다음 키워드에 대한 자연스러운 후기글을 작성해주세요.
키워드: {keyword}

요구사항:
- 첫 줄에 제목을 작성하고, 제목에는 반드시 키워드 "{keyword}"를 포함할 것
- 제목 다음 줄은 비워두고, 그 다음부터 본문 작성
- 본문은 실제 경험한 것처럼 구체적이고 생생하게 작성
- 긍정적이면서도 객관적인 톤 유지
- 본문은 2-3개 문단으로 구성
- 이모지는 사용하지 말 것
- 자연스러운 한국어 표현 사용

형식:
제목: [키워드를 포함한 제목]

[본문 내용]""",

            "introduction": f"""다음 키워드를 포함한 자연스러운 자기소개글을 작성해주세요.
키워드: {keyword}

요구사항:
- 첫 줄에 제목을 작성하고, 제목에는 반드시 키워드 "{keyword}"를 포함할 것
- 제목 다음 줄은 비워두고, 그 다음부터 본문 작성
- 본문은 친근하고 따뜻한 톤으로 작성
- 본문은 2-3개 문단으로 구성
- 이모지는 사용하지 말 것
- 자연스러운 한국어 표현 사용

형식:
제목: [키워드를 포함한 제목]

[본문 내용]""",

            "question": f"""다음 키워드에 대한 자연스러운 질문글을 작성해주세요.
키워드: {keyword}

요구사항:
- 첫 줄에 제목을 작성하고, 제목에는 반드시 키워드 "{keyword}"를 포함할 것
- 제목 다음 줄은 비워두고, 그 다음부터 본문 작성
- 본문에서 궁금한 점을 구체적으로 질문
- 정중하고 예의바른 톤 유지
- 본문은 2-3개 문단으로 구성
- 이모지는 사용하지 말 것
- 자연스러운 한국어 표현 사용

형식:
제목: [키워드를 포함한 제목]

[본문 내용]"""
        }

        prompt = prompts.get(content_type, prompts["review"])

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        # 응답 텍스트를 제목과 본문으로 분리
        generated_text = response.text.strip()
        print(f"[DEBUG] AI 응답 원본:\n{generated_text}\n{'='*60}")

        # 줄 단위로 분리
        lines = [line.strip() for line in generated_text.split('\n') if line.strip()]

        if len(lines) == 0:
            raise Exception("AI가 빈 응답을 반환했습니다.")

        # 첫 번째 비어있지 않은 줄을 제목으로 사용
        title = lines[0]

        # "제목:", "제목 :", "##" 등의 프리픽스 제거
        for prefix in ['제목:', '제목 :', '##', '#', '**', '*']:
            if title.startswith(prefix):
                title = title[len(prefix):].strip()

        # 제목에서 마크다운 강조 제거
        title = title.replace('**', '').replace('*', '').strip()

        # 나머지를 본문으로 사용 (첫 줄 제외)
        if len(lines) > 1:
            content = '\n\n'.join(lines[1:])
        else:
            # 제목만 있고 본문이 없는 경우, 전체를 다시 파싱
            # 개행으로 구분된 원본 텍스트에서 첫 줄 이후를 본문으로
            split_point = generated_text.find('\n')
            if split_point > 0:
                content = generated_text[split_point:].strip()
            else:
                content = ""

        return {
            'title': title,
            'content': content
        }
    except Exception as e:
        raise Exception(f"AI 생성 실패: {str(e)}")

driver = None
is_logged_in = False

@app.route('/login', methods=['POST'])
def login():
    """로그인 정보를 클라이언트 측에서 저장하므로 서버에서는 성공만 반환"""
    try:
        data = request.json
        user_id = data.get('id')
        password = data.get('password')

        if not user_id or not password:
            return jsonify({'success': False, 'message': '아이디와 비밀번호를 입력해주세요.'}), 400

        # 실제 로그인은 /post 엔드포인트에서 수행됨
        return jsonify({'success': True, 'message': '로그인 정보가 저장되었습니다.'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'오류: {str(e)}'}), 500

@app.route('/post', methods=['POST'])
def create_post():
    global driver, is_logged_in

    try:
        data = request.json
        user_id = data.get('id')
        password = data.get('password')
        cafe_url = data.get('cafe_url')
        title = data.get('title')
        content = data.get('content')
        image_path = data.get('image_path')
        location = data.get('location')

        if not user_id or not password or not cafe_url or not title or not content:
            return jsonify({'success': False, 'message': '필수 항목을 모두 입력해주세요.'}), 400

        # 브라우저가 없거나 세션이 만료된 경우 새로 로그인
        need_login = False
        if driver is None or not is_logged_in:
            need_login = True
        else:
            # 드라이버가 유효한지 확인
            try:
                driver.current_url
            except:
                need_login = True

        # 로그인이 필요한 경우
        if need_login:
            try:
                # 기존 드라이버가 있으면 종료
                if driver is not None:
                    try:
                        driver.quit()
                    except:
                        pass

                # Chrome 옵션 설정
                options = webdriver.ChromeOptions()
                options.add_experimental_option("detach", True)
                options.add_experimental_option("excludeSwitches", ["enable-logging"])

                # Chrome 드라이버 실행
                driver = webdriver.Chrome(options=options)
                driver.maximize_window()

                # 네이버 로그인 페이지 이동
                driver.get("https://nid.naver.com/nidlogin.login")
                time.sleep(2)

                # 아이디 입력
                pyperclip.copy(user_id)
                driver.find_element(By.CSS_SELECTOR, "#id").click()
                ActionChains(driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
                time.sleep(1)

                # 비밀번호 입력
                pyperclip.copy(password)
                driver.find_element(By.CSS_SELECTOR, "#pw").click()
                ActionChains(driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
                time.sleep(1)

                # 로그인 버튼 클릭
                driver.find_element(By.CSS_SELECTOR, "#log\\.login").click()
                time.sleep(3)

                is_logged_in = True
            except Exception as e:
                if driver:
                    try:
                        driver.quit()
                    except:
                        pass
                    driver = None
                is_logged_in = False
                return jsonify({'success': False, 'message': f'로그인 실패: {str(e)}'}), 500

        # 카페 게시판 이동
        driver.get(cafe_url)
        time.sleep(3)

        # iframe 전환 시도 (구 네이버 카페)
        iframe_found = False
        for attempt in range(3):
            try:
                driver.switch_to.frame("cafe_main")
                iframe_found = True
                print(f"[INFO] iframe 전환 성공")
                time.sleep(1)
                break
            except Exception as e:
                print(f"[INFO] iframe 전환 시도 {attempt + 1}/3 실패 (신규 카페 구조일 수 있음)")
                time.sleep(1)

        # 글쓰기 버튼 찾기 (iframe 내부 또는 메인 페이지)
        write_btn_found = False

        # 시도 1: iframe 내부에서 찾기 (구 네이버 카페)
        if iframe_found:
            try:
                driver.execute_script("window.scrollTo(0, 500);")
                time.sleep(1)
                write_btn = driver.find_element(By.CSS_SELECTOR, "#writeFormBtn")
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", write_btn)
                time.sleep(0.5)
                write_btn.click()
                write_btn_found = True
                print(f"[INFO] 구 카페 구조: 글쓰기 버튼 클릭 성공")
                time.sleep(1)
            except Exception as e:
                print(f"[INFO] iframe 내부에서 글쓰기 버튼 찾기 실패: {str(e)}")

        # 시도 2: 메인 페이지에서 찾기 (신규 네이버 카페)
        if not write_btn_found:
            # iframe에서 나가기
            try:
                driver.switch_to.default_content()
            except:
                pass

            try:
                # 여러 선택자 시도
                selectors = [
                    "a[href*='write']",
                    "button[class*='write']",
                    ".btn-write",
                    "[data-testid='write-button']",
                    "a.gm-tcol-c"
                ]

                for selector in selectors:
                    try:
                        driver.execute_script("window.scrollTo(0, 500);")
                        time.sleep(0.5)
                        write_btn = driver.find_element(By.CSS_SELECTOR, selector)
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", write_btn)
                        time.sleep(0.5)
                        write_btn.click()
                        write_btn_found = True
                        print(f"[INFO] 신규 카페 구조: 선택자 '{selector}'로 글쓰기 버튼 클릭 성공")
                        time.sleep(2)
                        break
                    except:
                        continue
            except Exception as e:
                print(f"[INFO] 메인 페이지에서 글쓰기 버튼 찾기 실패: {str(e)}")

        if not write_btn_found:
            return jsonify({'success': False, 'message': '글쓰기 버튼을 찾을 수 없습니다. 카페 URL이 올바른지 확인해주세요.'}), 400

        # 새로 생긴 탭으로 이동
        time.sleep(5)  # 탭이 열릴 시간 확보
        driver.switch_to.window(driver.window_handles[-1])
        time.sleep(3)  # 페이지 로드 대기

        # 제목 입력
        try:
            # 제목 입력란이 로드될 때까지 재시도
            title_input = None
            for attempt in range(5):
                try:
                    title_input = driver.find_element(By.CSS_SELECTOR, ".textarea_input")
                    break
                except:
                    print(f"[INFO] 제목 입력란 찾기 시도 {attempt + 1}/5")
                    time.sleep(1)

            if title_input is None:
                return jsonify({'success': False, 'message': '제목 입력란을 찾을 수 없습니다. 페이지가 완전히 로드되지 않았을 수 있습니다.'}), 400

            title_input.send_keys(title)
            time.sleep(1)
        except Exception as e:
            return jsonify({'success': False, 'message': f'제목 입력 중 오류: {str(e)}'}), 400

        # 본문 영역 클릭 전 대기
        time.sleep(5)

        # 본문 영역 클릭 (재시도 로직 추가)
        try:
            content_area = None
            for attempt in range(5):
                try:
                    content_area = driver.find_element(By.CSS_SELECTOR, "p.se-text-paragraph")
                    break
                except:
                    print(f"[INFO] 본문 영역 찾기 시도 {attempt + 1}/5")
                    time.sleep(1)

            if content_area is None:
                return jsonify({'success': False, 'message': '본문 영역을 찾을 수 없습니다. 페이지가 완전히 로드되지 않았을 수 있습니다.'}), 400

            content_area.click()
            time.sleep(1)
        except Exception as e:
            return jsonify({'success': False, 'message': f'본문 영역 클릭 중 오류: {str(e)}'}), 400

        # 붙여넣기
        try:
            pyperclip.copy(content)
            ActionChains(driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
            time.sleep(1)
        except Exception as e:
            return jsonify({'success': False, 'message': f'본문 입력 중 오류: {str(e)}'}), 400

        # 이미지 업로드 (경로가 제공된 경우)
        if image_path:
            driver.find_element(By.CSS_SELECTOR, ".se-image-toolbar-button").click()
            time.sleep(1)

            pyperclip.copy(image_path)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(2)

        # 장소 추가 (장소가 제공된 경우)
        if location:
            driver.find_element(By.CSS_SELECTOR, ".se-map-toolbar-button").click()
            time.sleep(1)

            driver.find_element(By.CSS_SELECTOR, "input.react-autosuggest__input").send_keys(location)
            driver.find_element(By.CSS_SELECTOR, "input.react-autosuggest__input").send_keys(Keys.ENTER)
            time.sleep(2)

            driver.find_element(By.CSS_SELECTOR, "li.se-place-map-search-result-item").click()
            time.sleep(1)

            driver.find_element(By.CSS_SELECTOR, "li.se-place-map-search-result-item .se-place-add-button").click()
            time.sleep(1)

            driver.find_element(By.CSS_SELECTOR, ".se-popup-button.se-popup-button-confirm").click()
            time.sleep(1)

        # 임시등록 버튼 클릭
        driver.find_element(By.CSS_SELECTOR, "button.btn_temp_save").click()
        time.sleep(3)

        # 탭 닫기
        driver.close()

        # 기존 탭으로 돌아오기
        driver.switch_to.window(driver.window_handles[0])

        return jsonify({'success': True, 'message': '게시글이 임시저장되었습니다!'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'게시글 작성 실패: {str(e)}'}), 500

@app.route('/logout', methods=['POST'])
def logout():
    global driver, is_logged_in

    try:
        if driver:
            try:
                driver.quit()
            except Exception as e:
                print(f"[WARN] 드라이버 종료 중 오류: {str(e)}")
            finally:
                driver = None
        is_logged_in = False
        return jsonify({'success': True, 'message': '로그아웃 성공!'})

    except Exception as e:
        # 오류가 발생해도 상태는 초기화
        driver = None
        is_logged_in = False
        return jsonify({'success': True, 'message': '로그아웃 완료'})

@app.route('/status', methods=['GET'])
def status():
    global driver, is_logged_in

    # 드라이버가 있다고 표시되어 있지만 실제로는 닫혀있는 경우 확인
    if is_logged_in and driver:
        try:
            driver.current_url
        except:
            # 세션이 유효하지 않으면 초기화
            driver = None
            is_logged_in = False

    return jsonify({'logged_in': is_logged_in})

@app.route('/generate-content', methods=['POST'])
def generate_content():
    """AI를 사용하여 제목과 콘텐츠 생성"""
    try:
        data = request.json
        api_key = data.get('api_key')
        keyword = data.get('keyword')
        content_type = data.get('content_type')

        if not api_key or not keyword or not content_type:
            return jsonify({'success': False, 'message': 'API 키, 키워드, 콘텐츠 타입을 모두 입력해주세요.'}), 400

        # AI로 제목과 콘텐츠 생성
        result = generate_content_with_ai(api_key, keyword, content_type)

        return jsonify({'success': True, 'title': result['title'], 'content': result['content']})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/')
def index():
    return send_file('web_app.html')

if __name__ == '__main__':
    # 브라우저 자동 열기
    threading.Timer(1.5, lambda: webbrowser.open('http://localhost:8080')).start()

    print("=" * 60)
    print("네이버 카페 자동화 도구 서버가 시작되었습니다!")
    print("브라우저가 자동으로 열립니다...")
    print("주소: http://localhost:8080")
    print("종료하려면 Ctrl+C를 누르세요.")
    print("=" * 60)

    app.run(port=8080, debug=False)
