from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

options = webdriver.ChromeOptions()

options.add_experimental_option("prefs", {
    "credentials_enable_service": False,
    "profile.password_manager_enabled": False,
    "profile.password_manager_leak_detection": False,
})

options.add_argument("--disable-features=PasswordLeakDetection")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

driver.get("https://www.saucedemo.com/")

wait = WebDriverWait(driver, 10)

# usuario
username = wait.until(
    EC.visibility_of_element_located((By.ID, "user-name"))
)
username.send_keys("standard_user")

# password
password = wait.until(
    EC.visibility_of_element_located((By.ID, "password"))
)
password.send_keys("secret_sauce")

# boton login
login_button = wait.until(
    EC.element_to_be_clickable((By.XPATH, '//*[@id="login-button"]'))
)
login_button.click()

wait.until(
    EC.url_contains("inventory")
)

assert "inventory" in driver.current_url
print("Login exitoso")

# agregar producto al carrito
add_button = wait.until(
    EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))
)
add_button.click()

# validar contador del carrito
cart_badge = wait.until(
    EC.visibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge"))
)

assert cart_badge.text == "1"
print("Producto agregado al carrito")

# ir al carrito
cart_button = wait.until(
    EC.element_to_be_clickable((By.CLASS_NAME, "shopping_cart_link"))
)
cart_button.click()

wait.until(
    EC.url_contains("cart")
)

assert "cart" in driver.current_url
print("Carrito abierto")

# iniciar checkout
checkout_button = wait.until(
    EC.element_to_be_clickable((By.ID, "checkout"))
)
checkout_button.click()

wait.until(
    EC.url_contains("checkout-step-one")
)

# completar datos de checkout
first_name = wait.until(
    EC.visibility_of_element_located((By.ID, "first-name"))
)
first_name.send_keys("Matias")

last_name = wait.until(
    EC.visibility_of_element_located((By.ID, "last-name"))
)
last_name.send_keys("Rojas")

postal_code = wait.until(
    EC.visibility_of_element_located((By.ID, "postal-code"))
)
postal_code.send_keys("7500000")

continue_button = wait.until(
    EC.element_to_be_clickable((By.ID, "continue"))
)
continue_button.click()

wait.until(
    EC.url_contains("checkout-step-two")
)

print("Datos de checkout ingresados")

# finalizar compra
finish_button = wait.until(
    EC.element_to_be_clickable((By.ID, "finish"))
)
finish_button.click()

# validar compra exitosa
success_message = wait.until(
    EC.visibility_of_element_located((By.CLASS_NAME, "complete-header"))
)

assert success_message.text == "Thank you for your order!"
print("Compra finalizada correctamente")

input("Presiona ENTER para cerrar el navegador...")
driver.quit()