from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from app.extensions import db
from app.models.event import Event
from app.models.user import User


def _click_nav(driver, href, timeout=8):
    link = WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, f"nav a[href='{href}']"))
    )
    driver.execute_script("arguments[0].click();", link)
    WebDriverWait(driver, timeout).until(EC.url_contains(href))


def _click_button(driver, by, selector, timeout=8):
    btn = WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, selector))
    )
    driver.execute_script("arguments[0].click();", btn)


def _fill_field(driver, name, value, timeout=8):
    def _set_value(drv):
        field = WebDriverWait(drv, timeout).until(
            EC.element_to_be_clickable((By.NAME, name))
        )
        field.clear()
        field.send_keys(value)
        return drv.find_element(By.NAME, name).get_attribute("value") == value

    WebDriverWait(
        driver, timeout, ignored_exceptions=(StaleElementReferenceException,)
    ).until(_set_value)


def _wait_for_text(driver, expected_text, timeout=8):
    wait = WebDriverWait(
        driver, timeout, ignored_exceptions=(StaleElementReferenceException,)
    )

    def _has_text(drv):
        if drv.execute_script("return document.readyState") != "complete":
            return False
        text = drv.find_element(By.TAG_NAME, "body").text
        return text if expected_text in text else False

    try:
        return wait.until(_has_text)
    except Exception as exc:
        raise AssertionError(
            f"Timed out waiting for {expected_text!r} at {driver.current_url}; "
            f"body={driver.find_element(By.TAG_NAME, 'body').text[:300]!r}"
        ) from exc


def test_organizer_creates_event_and_views_report_e2e(live_server, driver):
    base_url, _ = live_server

    driver.get(f"{base_url}/register")
    _fill_field(driver, "name", "Organizer Rafin")
    _fill_field(driver, "email", "org@ruet.ac.bd")
    _fill_field(driver, "password", "pass123")
    Select(driver.find_element(By.NAME, "role")).select_by_value("organizer")
    _click_button(driver, By.CSS_SELECTOR, "button[type='submit']")

    _wait_for_text(driver, "Registration successful")
    _fill_field(driver, "email", "org@ruet.ac.bd")
    _fill_field(driver, "password", "pass123")
    _click_button(driver, By.CSS_SELECTOR, "button[type='submit']")

    _wait_for_text(driver, "Welcome, Organizer Rafin!")
    _click_nav(driver, "/events")
    _wait_for_text(driver, "Create Event")

    _fill_field(driver, "title", "AI Summit")
    _fill_field(driver, "event_date", "2026-12-30")
    _fill_field(driver, "venue", "Auditorium")
    _fill_field(driver, "capacity", "40")
    _click_button(driver, By.XPATH, "//button[text()='Create Event']")

    page_text = _wait_for_text(driver, "AI Summit")
    assert "0 / 40 (40 left)" in page_text

    _click_nav(driver, "/reports")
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
    _fill_field(driver, "name", "Student Ayesha")
    _fill_field(driver, "email", "ayesha@ruet.ac.bd")
    _fill_field(driver, "password", "pw123")
    Select(driver.find_element(By.NAME, "role")).select_by_value("student")
    _click_button(driver, By.CSS_SELECTOR, "button[type='submit']")

    _wait_for_text(driver, "Registration successful")
    _fill_field(driver, "email", "ayesha@ruet.ac.bd")
    _fill_field(driver, "password", "pw123")
    _click_button(driver, By.CSS_SELECTOR, "button[type='submit']")

    _wait_for_text(driver, "Welcome, Student Ayesha!")
    _click_nav(driver, "/events")
    _wait_for_text(driver, "Robotics Expo")
    _click_button(driver, By.XPATH, "//button[text()='Register']")

    body_after_book = _wait_for_text(driver, "Registration confirmed")
    assert "1 / 10 (9 left)" in body_after_book

    _click_nav(driver, "/notifications")
    notif_text = _wait_for_text(driver, "Registered for: Robotics Expo")
    assert "Registered for: Robotics Expo" in notif_text

    _click_nav(driver, "/events")
    _wait_for_text(driver, "Cancel Seat")
    _click_button(driver, By.XPATH, "//button[text()='Cancel Seat']")
    body_after_cancel = _wait_for_text(driver, "Registration cancelled")
    assert "0 / 10 (10 left)" in body_after_cancel
