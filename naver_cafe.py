# 네이버 로그인
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
import pyperclip
import pyautogui

id = "아이디"
pw = "비밀번호"

driver = webdriver.Chrome()

driver.get("https://nid.naver.com/nidlogin.login")

# 아이디와 비밀번호를 클립보드에 복사
pyperclip.copy(id)
driver.find_element(By.CSS_SELECTOR, "#id").click()
driver.find_element(By.CSS_SELECTOR, "#id").send_keys(Keys.CONTROL, 'v')

pyperclip.copy(pw)
driver.find_element(By.CSS_SELECTOR, "#pw").click()
driver.find_element(By.CSS_SELECTOR, "#pw").send_keys(Keys.CONTROL, 'v')

# 로그인 버튼 클릭
driver.find_element(By.CSS_SELECTOR, "#log\\.login").click()
time.sleep(1)


# 카페 게시판 목록 이동
url = "https://cafe.naver.com/f-e/cafes/10912875/menus/143?viewType=L"
driver.get(url)

driver.switch_to.frame("cafe_main")

# 글쓰기 버튼 클릭
driver.find_element(By.CSS_SELECTOR, "#writeFormBtn").click()
time.sleep(1)

# 마지막 탭으로 이동
driver.switch_to.window(driver.window_handles[-1])


# 제목 입력
title = "제목을 입력해 주세요."
driver.find_element(By.CSS_SELECTOR, ".textarea_input").send_keys(title)



# 본문 입력
본문 = "본문을 입력해 주세요."

pyperclip.copy(본문)
driver.find_element(By.CSS_SELECTOR, ".se-text").click()
action = ActionChains(driver)
action.key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()

# 사진 업로드

# 사진 추가 버튼 클릭
driver.find_element(By.CSS_SELECTOR, ".se-image-toolbar-button").click()
time.sleep(1)

# 이미지 파일 경로를 클립보드에 저장
image_path = r"C:\Users\jin\Downloads\썸네일.png"
pyperclip.copy(image_path)

# 클립보드의 내용을 붙여넣기 (윈도우 기능 사용)
pyautogui.hotkey('ctrl', 'v')  # 클립보드 내용 붙여넣기
pyautogui.press('enter')  # 엔터 입력



# 장소 추가
장소 = "강남맛집"

# 장소 추가 버튼 클릭
driver.find_element(By.CSS_SELECTOR, ".se-map-toolbar-button").click()
time.sleep(1)

# 장소 검색 입력
driver.find_element(By.CSS_SELECTOR, "input.react-autosuggest__input").send_keys(장소)
driver.find_element(By.CSS_SELECTOR, "input.react-autosuggest__input").send_keys(Keys.ENTER)
time.sleep(2)

# 검색 결과 중 첫 번째 결과 선택
driver.find_element(By.CSS_SELECTOR, "li.se-place-map-search-result-item").click()
time.sleep(1)

# 추가 버튼 클릭
driver.find_element(By.CSS_SELECTOR, "li.se-place-map-search-result-item .se-place-add-button").click()
time.sleep(1)

# 확인 버튼 클릭
driver.find_element(By.CSS_SELECTOR, ".se-popup-button.se-popup-button-confirm").click()
time.sleep(1)


# 임시등록 버튼 클릭
driver.find_element(By.CSS_SELECTOR, "button.btn_temp_save").click()
time.sleep(3)

# 탭 닫기
driver.close()

# 기존 탭으로 돌아오기
driver.switch_to.window(driver.window_handles[0])