from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from app.extensions import db
from app.models.event import Event
from app.models.user import User


def _wait_for_text(driver, expected_text, timeout=8):
    wait = WebDriverWait(
        driver, timeout, ignored_exceptions=(StaleElementReferenceException,)
    )

    def _has_text(drv):
        if drv.execute_script("return document.readyState") != "complete":
            return False
        text = drv.find_element(By.TAG_NAME, "body").text
        return text if expected_text in text else False

    return wait.until(_has_text)


def test_organizer_creates_event_and_views_report_e2e(live_server, driver):
    base_url, _ = live_server

    driver.get(f"{base_url}/register")
    driver.find_element(By.NAME, "name").send_keys("Organizer Rafin")
    driver.find_element(By.NAME, "email").send_keys("org@ruet.ac.bd")
    driver.find_element(By.NAME, "password").send_keys("pass123")
    Select(driver.find_element(By.NAME, "role")).select_by_value("organizer")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    _wait_for_text(driver, "Registration successful")
    driver.find_element(By.NAME, "email").send_keys("org@ruet.ac.bd")
    driver.find_element(By.NAME, "password").send_keys("pass123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    _wait_for_text(driver, "Welcome, Organizer Rafin!")
    WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.LINK_TEXT, "Events"))
    ).click()
    _wait_for_text(driver, "Create Event")

    driver.find_element(By.NAME, "title").send_keys("AI Summit")
    driver.find_element(By.NAME, "event_date").send_keys("2026-12-30")
    driver.find_element(By.NAME, "venue").send_keys("Auditorium")
    driver.find_element(By.NAME, "capacity").send_keys("40")
    driver.find_element(By.XPATH, "//button[text()='Create Event']").click()

    page_text = _wait_for_text(driver, "AI Summit")
    assert "0 / 40 (40 left)" in page_text

    reports_link = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='/reports']"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", reports_link)
    reports_link.click()
    report_text = _wait_for_text(driver, "Organizer Event Report")
    assert "AI Summit" in report_text
    assert "40" in report_text


def test_student_registers_checks_notification_and_cancels_seat_e2e(live_server, driver):
    base_url, app = live_server

    with app.app_context():
        organizer = User(name="Org", email="org@ruet.ac.bd", role="organizer")
        organizer.set_password("pw")
        db.session.add(organizer)
        db.session.commit()

        event = Event(
            title="Robotics Expo",
            event_date="2026-12-31",
            venue="CSE Lawn",
            capacity=10,
            status="active",
            organizer_id=organizer.id,
        )
        db.session.add(event)
        db.session.commit()

    driver.get(f"{base_url}/register")
    driver.find_element(By.NAME, "name").send_keys("Student Ayesha")
    driver.find_element(By.NAME, "email").send_keys("ayesha@ruet.ac.bd")
    driver.find_element(By.NAME, "password").send_keys("pw123")
    Select(driver.find_element(By.NAME, "role")).select_by_value("student")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    _wait_for_text(driver, "Registration successful")
    driver.find_element(By.NAME, "email").send_keys("ayesha@ruet.ac.bd")
    driver.find_element(By.NAME, "password").send_keys("pw123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    _wait_for_text(driver, "Welcome, Student Ayesha!")
    WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.LINK_TEXT, "Events"))
    ).click()
    _wait_for_text(driver, "Robotics Expo")
    driver.find_element(By.XPATH, "//button[text()='Register']").click()

    body_after_book = _wait_for_text(driver, "Registration confirmed")
    assert "1 / 10 (9 left)" in body_after_book

    WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.LINK_TEXT, "Notifications"))
    ).click()
    notif_text = _wait_for_text(driver, "Registered for: Robotics Expo")
    assert "Registered for: Robotics Expo" in notif_text

    WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.LINK_TEXT, "Events"))
    ).click()
    _wait_for_text(driver, "Cancel Seat")
    driver.find_element(By.XPATH, "//button[text()='Cancel Seat']").click()
    body_after_cancel = _wait_for_text(driver, "Registration cancelled")
    assert "0 / 10 (10 left)" in body_after_cancel
