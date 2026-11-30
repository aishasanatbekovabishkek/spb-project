import pytest
from playwright.sync_api import Page, expect
import time

def test_user_registration_and_login(page: Page):
    # 1. Открываю сайт (внутри Docker используем имя сервиса frontend)
    print("ШАГ 1: Открываю сайт")
    page.goto("http://frontend:80")
    
    # 2. Нажимаю кнопку "Войти"
    print("ШАГ 2: Нажимаю 'Войти'")
    page.click("text=Войти")
    
    # 3. Переключаюсь на вкладку "Регистрация"
    print("ШАГ 3: Переключаюсь на 'Регистрация'")
    page.click("text=Регистрация")
    
    # 4. Заполняю форму (генерирую случайную почту, чтобы не было конфликтов)
    print("ШАГ 4: Заполняю форму")
    test_email = f"test_{int(time.time())}@example.com"
    page.fill("input[type='email']", test_email)
    page.fill("input[type='password']", "Password123!")
    
    # 5. Нажимаю кнопку "Создать аккаунт"
    print("ШАГ 5: Нажимаю 'Создать аккаунт'")
    page.click("text=Создать аккаунт")
    
    # 6. ПРОВЕРКА АВТОРИЗАЦИИ: Жду появления кнопки "Выйти" (её нет у неавторизованных)
    print("ШАГ 6: Проверяю кнопку 'Выйти'")
    expect(page.locator("text=Выйти")).to_be_visible(timeout=5000)
    print(f"Успешная регистрация с почтой: {test_email}")
    
    # 7. Переход в защищенный раздел "Вакансии"
    print("ШАГ 7: Перехожу в 'Вакансии'")
    page.locator("text=Вакансии").first.click()
    expect(page.locator("h1:has-text('Поиск вакансий')")).to_be_visible(timeout=5000)
    
    # 8. Поиск вакансии по ключевому слову "Python"
    print("ШАГ 8: Ищу вакансию 'Python'")
    page.fill("input[aria-label='Поиск вакансий']", "Python")
    page.click("button:has-text('Найти')")
    expect(page.get_by_role("heading", name="Python-разработчик")).to_be_visible(timeout=10000)
    
    # 9. Сохранение вакансии (ждем, пока кнопка станет активной)
    print("ШАГ 9: Нажимаю 'Сохранить'")
    expect(page.locator("button:has-text('Сохранить')").first).to_be_enabled(timeout=10000)
    page.locator("button:has-text('Сохранить')").first.click()
    print("Вакансия сохранена!")
    
    # 10. СОЗДАНИЕ ОТКЛИКА 
    print("ШАГ 10: Пытаюсь добавить отклик")
    # Ждем 2 секунды, чтобы уведомление о сохранении исчезло
    page.wait_for_timeout(2000) 

    # Ищем кнопку по её классу (api-primary-button), так как это надежнее текста
    apply_button = page.locator("button.api-primary-button").first

    # Ждем, пока она станет активной
    expect(apply_button).to_be_enabled(timeout=10000)

    # Нажимаем
    apply_button.click()
    print("Нажал на 'Добавить отклик'")

    # Ждем появления сообщения об успехе
    expect(page.locator("text=добавлен в трекер")).to_be_visible(timeout=5000)
    print("Отклик успешно создан!")

    # 11. Переход в раздел "Мои отклики"
    print("ШАГ 11: Перехожу в 'Мои отклики'")
    page.locator("text=Мои отклики").first.click()
    expect(page.locator("h1:has-text('Мои отклики')")).to_be_visible(timeout=5000)

    # 12. Изменение статуса отклика
    print("ШАГ 12: Меняю статус на HR-собеседование")

    status_select = page.locator(
        "select[aria-label='Изменить статус отклика']"
    ).first

    expect(status_select).to_have_value("applied")

    # Ждём именно успешный ответ backend на PATCH.
    with page.expect_response(
        lambda response: (
            "/api/v1/applications/" in response.url
            and "/status" in response.url
            and response.request.method == "PATCH"
            and response.status == 200
        )
    ):
        status_select.select_option("hr_interview")

    expect(status_select).to_have_value("hr_interview")
    print("Статус изменён через API")

    # 13. Обновляем страницу
    print("ШАГ 13: Обновляю страницу")

    page.reload()

    # JWT в текущей реализации хранится в памяти.
    # Поэтому после reload нужно снова войти.
    print("ШАГ 14: Повторно вхожу в тот же аккаунт")

    page.get_by_role(
        "button", name="Войти"
    ).first.click()

    page.fill("input[type='email']", test_email)
    page.fill("input[type='password']", "Password123!")

    page.get_by_role(
        "button", name="Войти", exact=True
    ).last.click()

    expect(
        page.get_by_role("button", name="Выйти")
    ).to_be_visible(timeout=10000)

    # 15. Снова открываем отклики
    print("ШАГ 15: Снова открываю 'Мои отклики'")

    page.get_by_role(
        "button", name="Мои отклики"
    ).click()

    expect(
        page.get_by_role(
            "heading", name="Мои отклики", exact=True
        ).first
    ).to_be_visible(timeout=10000)

    # 16. Проверяем, сохранился ли статус
    print("ШАГ 16: Проверяю сохранённый статус")

    status_select = page.locator(
        "select[aria-label='Изменить статус отклика']"
    ).first

    expect(status_select).to_have_value(
        "hr_interview", timeout=10000
    )

    print("Статус hr_interview сохранился!")

    # 17. Открываем историю
    print("ШАГ 17: Проверяю историю переходов")

    page.get_by_role(
        "button", name="Показать историю"
    ).first.click()

    history_items = page.locator(".history-item")

    expect(history_items).to_have_count(
        2, timeout=10000
    )

    expect(history_items.nth(0)).to_contain_text(
        "Создан отклик → Отклик отправлен"
    )

    expect(history_items.nth(1)).to_contain_text(
        "Отклик отправлен → Собеседование с HR"
    )

    print("Обе записи истории сохранились!")
    print("E2E-СЦЕНАРИЙ УСПЕШНО ПРОЙДЕН!")
