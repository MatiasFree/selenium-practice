from pathlib import Path
from datetime import datetime

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "https://www.saucedemo.com/"

EVIDENCE_BASE_DIR = Path(__file__).parent / "evidencias"
RUN_ID = datetime.now().strftime("Flujo_De_Pruebas_%Y%m%d_%H%M%S")#Acá se modifica el nombre de la carpeta con evidencias.
EVIDENCE_DIR = EVIDENCE_BASE_DIR / RUN_ID


def guardar_evidencia(driver, caso, paso, nombre):
    carpeta_caso = EVIDENCE_DIR / caso
    carpeta_caso.mkdir(parents=True, exist_ok=True)
    ruta = carpeta_caso / f"{paso:02d}_{nombre}.png"
    driver.save_screenshot(str(ruta))


@pytest.fixture(scope="session")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-features=PasswordLeakDetection")
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })

    print("EJECUTANDO UNA SOLA SESION DE CHROME")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    yield driver
    driver.quit()


def limpiar_estado(driver):
    driver.get(BASE_URL)
    driver.delete_all_cookies()
    driver.execute_script("window.localStorage.clear();")
    driver.execute_script("window.sessionStorage.clear();")
    driver.get(BASE_URL)


def click_element(driver, by, value):
    wait = WebDriverWait(driver, 10)
    element = wait.until(EC.element_to_be_clickable((by, value)))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    element.click()


def type_text(driver, by, value, text):
    wait = WebDriverWait(driver, 10)
    element = wait.until(EC.visibility_of_element_located((by, value)))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    element.click()
    element.clear()
    element.send_keys(text)


def login(driver, user="standard_user", password_text="secret_sauce"):
    limpiar_estado(driver)

    type_text(driver, By.ID, "user-name", user)
    type_text(driver, By.ID, "password", password_text)
    click_element(driver, By.ID, "login-button")


def iniciar_checkout(driver):
    wait = WebDriverWait(driver, 10)

    login(driver)
    wait.until(EC.url_contains("inventory"))

    click_element(driver, By.ID, "add-to-cart-sauce-labs-backpack")
    click_element(driver, By.CLASS_NAME, "shopping_cart_link")
    wait.until(EC.url_contains("cart"))

    click_element(driver, By.ID, "checkout")
    wait.until(EC.url_contains("checkout-step-one"))


def validar_error_checkout(driver, texto_esperado):
    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )

    assert texto_esperado in error.text


def test_login_exitoso(driver):
    caso = "caso_01_login_exitoso"

    limpiar_estado(driver)
    guardar_evidencia(driver, caso, 1, "login_page")

    type_text(driver, By.ID, "user-name", "standard_user")
    type_text(driver, By.ID, "password", "secret_sauce")
    click_element(driver, By.ID, "login-button")

    WebDriverWait(driver, 10).until(
        EC.url_contains("inventory")
    )

    guardar_evidencia(driver, caso, 2, "login_exitoso_inventory")

    assert "inventory" in driver.current_url


def test_login_fallido_password_incorrecta(driver):
    caso = "caso_02_login_fallido_password_incorrecta"

    limpiar_estado(driver)
    guardar_evidencia(driver, caso, 1, "login_page")

    type_text(driver, By.ID, "user-name", "standard_user")
    type_text(driver, By.ID, "password", "password_mala")
    click_element(driver, By.ID, "login-button")

    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )

    guardar_evidencia(driver, caso, 2, "mensaje_error_login")

    assert "Username and password do not match" in error.text


def test_agregar_producto_al_carrito(driver):
    caso = "caso_03_agregar_producto_al_carrito"

    login(driver)
    WebDriverWait(driver, 10).until(EC.url_contains("inventory"))
    guardar_evidencia(driver, caso, 1, "inventory_sin_producto")

    click_element(driver, By.ID, "add-to-cart-sauce-labs-backpack")

    badge = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge"))
    )

    guardar_evidencia(driver, caso, 2, "producto_agregado_carrito")

    assert badge.text == "1"


def test_quitar_producto_del_carrito(driver):
    caso = "caso_04_quitar_producto_del_carrito"

    login(driver)
    WebDriverWait(driver, 10).until(EC.url_contains("inventory"))
    guardar_evidencia(driver, caso, 1, "inventory_sin_producto")

    click_element(driver, By.ID, "add-to-cart-sauce-labs-backpack")
    guardar_evidencia(driver, caso, 2, "producto_agregado")

    click_element(driver, By.ID, "remove-sauce-labs-backpack")

    add_button = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "add-to-cart-sauce-labs-backpack"))
    )

    guardar_evidencia(driver, caso, 3, "producto_removido")

    assert add_button.is_displayed()


def test_checkout_completo_exitoso(driver):
    caso = "caso_05_checkout_completo_exitoso"
    wait = WebDriverWait(driver, 10)

    login(driver)
    wait.until(EC.url_contains("inventory"))
    guardar_evidencia(driver, caso, 1, "inventory_login_exitoso")

    click_element(driver, By.ID, "add-to-cart-sauce-labs-backpack")
    guardar_evidencia(driver, caso, 2, "producto_agregado")

    click_element(driver, By.CLASS_NAME, "shopping_cart_link")
    wait.until(EC.url_contains("cart"))
    guardar_evidencia(driver, caso, 3, "carrito_con_producto")

    click_element(driver, By.ID, "checkout")
    wait.until(EC.url_contains("checkout-step-one"))
    guardar_evidencia(driver, caso, 4, "checkout_datos_cliente")

    type_text(driver, By.ID, "first-name", "Matias")
    type_text(driver, By.ID, "last-name", "Rojas")
    type_text(driver, By.ID, "postal-code", "7500000")
    guardar_evidencia(driver, caso, 5, "datos_cliente_ingresados")

    click_element(driver, By.ID, "continue")
    wait.until(EC.url_contains("checkout-step-two"))
    guardar_evidencia(driver, caso, 6, "resumen_checkout")

    click_element(driver, By.ID, "finish")

    success = wait.until(
        EC.visibility_of_element_located((By.CLASS_NAME, "complete-header"))
    )

    guardar_evidencia(driver, caso, 7, "compra_finalizada")

    assert success.text == "Thank you for your order!"


def test_checkout_sin_nombre(driver):
    caso = "caso_06_checkout_sin_nombre"

    iniciar_checkout(driver)
    guardar_evidencia(driver, caso, 1, "checkout_datos_cliente_vacio")

    type_text(driver, By.ID, "last-name", "Rojas")
    type_text(driver, By.ID, "postal-code", "7500000")
    guardar_evidencia(driver, caso, 2, "checkout_sin_nombre")

    click_element(driver, By.ID, "continue")

    validar_error_checkout(driver, "First Name is required")
    guardar_evidencia(driver, caso, 3, "error_nombre_requerido")


def test_checkout_sin_apellido(driver):
    caso = "caso_07_checkout_sin_apellido"

    iniciar_checkout(driver)
    guardar_evidencia(driver, caso, 1, "checkout_datos_cliente_vacio")

    type_text(driver, By.ID, "first-name", "Matias")
    type_text(driver, By.ID, "postal-code", "7500000")
    guardar_evidencia(driver, caso, 2, "checkout_sin_apellido")

    click_element(driver, By.ID, "continue")

    validar_error_checkout(driver, "Last Name is required")
    guardar_evidencia(driver, caso, 3, "error_apellido_requerido")


def test_checkout_sin_codigo_postal(driver):
    caso = "caso_08_checkout_sin_codigo_postal"

    iniciar_checkout(driver)
    guardar_evidencia(driver, caso, 1, "checkout_datos_cliente_vacio")

    type_text(driver, By.ID, "first-name", "Matias")
    type_text(driver, By.ID, "last-name", "Rojas")
    guardar_evidencia(driver, caso, 2, "checkout_sin_codigo_postal")

    click_element(driver, By.ID, "continue")

    validar_error_checkout(driver, "Postal Code is required")
    guardar_evidencia(driver, caso, 3, "error_codigo_postal_requerido")

    #Ejecutar con python3 -m pytest test_saucedemo.py -v -s