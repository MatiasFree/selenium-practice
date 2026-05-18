import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-features=PasswordLeakDetection")
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    yield driver
    driver.quit()


def login(driver, user="standard_user", password_text="secret_sauce"):
    wait = WebDriverWait(driver, 10)
    driver.get("https://www.saucedemo.com/")

    wait.until(EC.visibility_of_element_located((By.ID, "user-name"))).send_keys(user)
    wait.until(EC.visibility_of_element_located((By.ID, "password"))).send_keys(password_text)
    wait.until(EC.element_to_be_clickable((By.ID, "login-button"))).click()


def test_login_exitoso(driver):
    login(driver)
    WebDriverWait(driver, 10).until(EC.url_contains("inventory"))
    assert "inventory" in driver.current_url


def test_login_fallido_password_incorrecta(driver):
    login(driver, "standard_user", "password_mala")

    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )

    assert "Username and password do not match" in error.text


def test_agregar_producto_al_carrito(driver):
    login(driver)
    wait = WebDriverWait(driver, 10)

    wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))).click()

    badge = wait.until(
        EC.visibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge"))
    )

    assert badge.text == "1"


def test_quitar_producto_del_carrito(driver):
    login(driver)
    wait = WebDriverWait(driver, 10)

    wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))).click()
    wait.until(EC.element_to_be_clickable((By.ID, "remove-sauce-labs-backpack"))).click()

    add_button = wait.until(
        EC.visibility_of_element_located((By.ID, "add-to-cart-sauce-labs-backpack"))
    )

    assert add_button.is_displayed()


def test_checkout_completo_exitoso(driver):
    login(driver)
    wait = WebDriverWait(driver, 10)

    wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))).click()
    wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "shopping_cart_link"))).click()
    wait.until(EC.element_to_be_clickable((By.ID, "checkout"))).click()

    wait.until(EC.visibility_of_element_located((By.ID, "first-name"))).send_keys("Matias")
    driver.find_element(By.ID, "last-name").send_keys("Rojas")
    driver.find_element(By.ID, "postal-code").send_keys("7500000")

    wait.until(EC.element_to_be_clickable((By.ID, "continue"))).click()
    wait.until(EC.element_to_be_clickable((By.ID, "finish"))).click()

    success = wait.until(
        EC.visibility_of_element_located((By.CLASS_NAME, "complete-header"))
    )

    assert success.text == "Thank you for your order!"