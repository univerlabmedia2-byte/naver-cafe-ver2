from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
import pyperclip

def write_post(driver, title, content):
    """
    게시글 제목과 본문을 작성하는 함수

    Args:
        driver: Selenium WebDriver 객체
        title: 게시글 제목
        content: 게시글 본문 내용
    """
    try:
        # 제목 입력
        driver.find_element(By.CSS_SELECTOR, ".textarea_input").send_keys(title)
        time.sleep(1)

        # 본문 영역 클릭
        driver.find_element(By.CSS_SELECTOR, "p.se-text-paragraph").click()
        time.sleep(0.5)

        # 본문 내용 붙여넣기
        pyperclip.copy(content)
        ActionChains(driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
        time.sleep(1)

        return True
    except Exception as e:
        print(f"게시글 작성 중 오류 발생: {str(e)}")
        return False


# 예제 사용법
if __name__ == "__main__":
    # 제목 입력
    title = "안녕하세요."

    # 내용 입력
    content = """안녕하세요. 잭피디입니다.
    """

    # 드라이버가 있다고 가정 (실제로는 로그인 후 게시판으로 이동한 상태여야 함)
    # driver = webdriver.Chrome()
    # write_post(driver, title, content)
