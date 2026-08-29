import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    yield driver
    driver.quit()  # Пункт чек‑листа: код завершается вызовом driver.quit()

def test_dynamic_loading(driver):
    # Пункт: открыта страница https://the-internet.herokuapp.com/dynamic_loading/2
    driver.get("https://the-internet.herokuapp.com/dynamic_loading/2")

    wait = WebDriverWait(driver, 10)  # Явное ожидание вместо time.sleep

    # Пункт: найдена и кликнута кнопка Start
    start_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div.example button")))
    start_button.click()

    # Пункт: реализовано ожидание появления текста Hello World!
    # Ждём, пока элемент с текстом появится и будет виден
    hello_element = wait.until(EC.visibility_of_element_located((By.ID, "finish")))

    # Пункт: проверено, что появившийся текст равен Hello World!
    assert hello_element.text == "Hello World!", f"Ожидался текст 'Hello World!', но получен: {hello_element.text}"

    # Пункт: создан скриншот
    screenshot_path = "hello_world_screenshot.png"
    driver.save_screenshot(screenshot_path)
    # Можно вывести путь в лог, чтобы было видно, что скриншот действительно создан
    print(f"Скриншот сохранён: {os.path.abspath(screenshot_path)}")






    #коммит для Pull Reguest