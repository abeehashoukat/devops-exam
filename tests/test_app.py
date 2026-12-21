"""Selenium test. Usage:  python test_app.py http://<ALB-DNS-or-EC2-IP>"""
import sys
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost"
TASK = f"Selenium task {int(time.time())}"      # unique text for this run

options = webdriver.ChromeOptions()
if "--headless" in sys.argv:
    options.add_argument("--headless=new")
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)
try:
    driver.get(URL)

    # 1. Verify the page heading
    title = wait.until(EC.visibility_of_element_located((By.ID, "title")))
    assert title.text == "Release Manager", f"Wrong title: {title.text}"
    print("[PASS] Heading found:", title.text)

    # 2. Verify the backend responded (server info text)
    wait.until(lambda d: d.find_element(By.ID, "server-info").text.startswith("Served by"))
    print("[PASS]", driver.find_element(By.ID, "server-info").text)

    # 3. Add a task through the UI (frontend -> backend -> database)
    driver.find_element(By.ID, "task-input").send_keys(TASK)
    driver.find_element(By.ID, "add-btn").click()
    wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), TASK))
    print("[PASS] Task added and visible:", TASK)

    # 4. Reload page to prove it was saved in the database
    driver.refresh()
    wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), TASK))
    print("[PASS] Task persisted after reload")

    # 5. Search filters the list
    driver.find_element(By.ID, "search").send_keys("no-such-task-xyz")
    wait.until(EC.visibility_of_element_located((By.ID, "empty")))
    print("[PASS] Search filter works")
    driver.find_element(By.ID, "search").clear()
    driver.refresh()

    # 6. Dashboard numbers come from the API
    wait.until(lambda d: "done" in d.find_element(By.ID, "stats").text)
    print("[PASS] Stats:", driver.find_element(By.ID, "stats").text)

    # 7. Navigate to Projects and add one
    driver.find_element(By.CSS_SELECTOR, "[data-tab=projects]").click()
    driver.find_element(By.CSS_SELECTOR, "#projects [name=name]").send_keys(TASK)
    driver.find_element(By.CSS_SELECTOR, "#projects button").click()
    wait.until(EC.text_to_be_present_in_element((By.ID, "projects-items"), TASK))
    print("[PASS] Navigation and new project")

    driver.save_screenshot("selenium_result.png")
    print("ALL TESTS PASSED")
finally:
    driver.quit()
