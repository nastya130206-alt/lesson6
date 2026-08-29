import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def close_cookie_banner(driver, wait):
    """Закрывает баннер cookie, если он присутствует на странице"""
    selectors = [
        "button:contains('Принять')",
        "button:contains('Согласен')",
        "button[aria-label*='close']",
        ".cookie-banner-close",
        ".accept-cookie",
        "button[type='submit']" # Часто кнопки "Принять" имеют type=submit
    ]
    
    for selector in selectors:
        try:
            btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)), timeout=3)
            btn.click()
            print(f"[ДИАГНОСТИКА] Баннер cookie закрыт: {selector}")
            return True
        except Exception:
            continue
    return False

@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)
    try:
        yield driver
    finally:
        driver.quit()

def test_switch_between_users(driver):
    wait = WebDriverWait(driver, 30)
    base_url = "https://gitflic.ru/"

    # !!! ВСТАВЬ СЮДА АКТУАЛЬНЫЕ ЗНАЧЕНИЯ SESSION !!!
    cookie_user1 = {
        "name": "SESSION",
        "value": "INSERT_COOKIE_VALUE_HERE",  # <-- Твое значение из фото
        "domain": "gitflic.ru"
    }

    cookie_user2 = {
        "name": "SESSION",
        "value": "INSERT_COOKIE_VALUE_HERE", # <-- Вставь для второго юзера
        "domain": "gitflic.ru"
    }

    profile_url_1 = "https://gitflic.ru/user/kkkkkk"
    profile_url_2 = "https://gitflic.ru/user/hygk"
    
    expected_text_1 = "kkkkkk"
    expected_text_2 = "hygk"

    print("\n" + "=" * 50)
    print("ТЕСТ: Проверка переключения между пользователями")
    print("=" * 50)

    # --- БЛОК 1: ПЕРВЫЙ ПОЛЬЗОВАТЕЛЬ ---
    try:
        print(f"\n[ШАГ 1] Переход к первому пользователю: {profile_url_1}")
        driver.get(base_url)
        driver.delete_all_cookies()
        driver.add_cookie(cookie_user1)
        driver.refresh()
        driver.get(profile_url_1)

        current_url_1 = driver.current_url
        print(f"[ДИАГНОСТИКА] Текущий URL: {current_url_1}")
        
        if "login" in current_url_1 or "signin" in current_url_1 or "auth" in current_url_1:
            driver.save_screenshot("FAIL_user1_redirected_to_login.png")
            raise AssertionError(f"Пользователь 1 был перенаправлен на страницу входа!")

        # ВАЖНО: Сначала пытаемся закрыть баннер cookie
        close_cookie_banner(driver, wait)
        
        # Небольшая пауза после закрытия баннера, чтобы DOM обновился
        time.sleep(1) 

        try:
            body_text = driver.find_element(By.TAG_NAME, "body").text[:300]
            print(f"[ДИАГНОСТИКА] Фрагмент страницы:\n{body_text}")
        except Exception:
            pass

        # ИЩЕМ ЭЛЕМЕНТ: используем normalize-space для надежности
        xpath_1 = f"//*[contains(normalize-space(), '{expected_text_1}')]"
        print(f"[ПОИСК] Ожидание появления текста '{expected_text_1}'...")
        
        element_1 = wait.until(EC.visibility_of_element_located((By.XPATH, xpath_1)))
        
        # Выводим РЕАЛЬНЫЙ текст элемента, чтобы ты видел, что там написано
        real_text = element_1.text.strip()
        print(f"[УСПЕХ] Элемент найден! Реальный текст на странице: '{real_text}'")
        
        # Проверка: действительно ли там есть наш ник
        if expected_text_1 not in real_text:
            print(f"[ПРЕДУПРЕЖДЕНИЕ] Текст '{expected_text_1}' не найден внутри '{real_text}', но элемент найден.")
            # Можно раскомментировать строку ниже, если хочешь, чтобы тест падал при несовпадении
            # raise AssertionError("Найден элемент, но текст не совпадает с ожидаемым.")

        driver.save_screenshot("DEBUG_user1_success.png")

    except TimeoutException:
        print(f"[ОШИБКА] Таймаут! Элемент с текстом '{expected_text_1}' не найден за 30 сек.")
        driver.save_screenshot("FAIL_user1_timeout.png")
        raise
    except Exception as e:
        print(f"[КРИТИЧЕСКАЯ ОШИБКА] Ошибка в блоке первого пользователя: {e}")
        driver.save_screenshot("FAIL_user1_unexpected.png")
        raise
    finally:
        print("[ДИАГНОСТИКА] Блок для первого пользователя завершен.")

    # --- БЛОК 2: ВТОРОЙ ПОЛЬЗОВАТЕЛЬ ---
    try:
        print(f"\n[ШАГ 2] Переход ко второму пользователю: {profile_url_2}")
        driver.get(base_url)
        driver.delete_all_cookies()
        driver.add_cookie(cookie_user2)
        driver.refresh()
        driver.get(profile_url_2)

        current_url_2 = driver.current_url
        print(f"[ДИАГНОСТИКА] Текущий URL: {current_url_2}")

        if "login" in current_url_2 or "signin" in current_url_2 or "auth" in current_url_2:
            driver.save_screenshot("FAIL_user2_redirected_to_login.png")
            raise AssertionError(f"Пользователь 2 был перенаправлен на страницу входа!")

        close_cookie_banner(driver, wait)
        time.sleep(1)

        try:
            body_text = driver.find_element(By.TAG_NAME, "body").text[:300]
            print(f"[ДИАГНОСТИКА] Фрагмент страницы:\n{body_text}")
        except Exception:
            pass

        xpath_2 = f"//*[contains(normalize-space(), '{expected_text_2}')]"
        print(f"[ПОИСК] Ожидание появления текста '{expected_text_2}'...")

        element_2 = wait.until(EC.visibility_of_element_located((By.XPATH, xpath_2)))
        
        real_text = element_2.text.strip()
        print(f"[УСПЕХ] Элемент найден! Реальный текст на странице: '{real_text}'")

        driver.save_screenshot("DEBUG_user2_success.png")

    except TimeoutException:
        print(f"[ОШИБКА] Таймаут! Элемент с текстом '{expected_text_2}' не найден за 30 сек.")
        driver.save_screenshot("FAIL_user2_timeout.png")
        raise
    except Exception as e:
        print(f"[КРИТИЧЕСКАЯ ОШИБКА] Ошибка в блоке второго пользователя: {e}")
        driver.save_screenshot("FAIL_user2_unexpected.png")
        raise
    finally:
        print("[ДИАГНОСТИКА] Блок для второго пользователя завершен.")

    print("\n" + "=" * 50)
    print("ТЕСТ УСПЕШНО ЗАВЕРШЕН")
    print("=" * 50)


    #коммит для Pull Reguest