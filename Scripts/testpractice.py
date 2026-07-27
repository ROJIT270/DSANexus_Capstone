from selenium import webdriver
from selenium.webdriver.common.by import By

firefox_options = webdriver.FirefoxOptions()

driver = webdriver.Firefox(options=firefox_options)

driver .get ('https://iimscollege.edu.np')

clickButton = driver.find_element(By.CSS_SELECTOR, 'a.btn.btn-outline-primary')

driver.execute_script("arguments[0].click();", clickButton)

fullname = driver.find_element(By.CSS_SELECTOR, "input[name='Fullname']")
fullname.send_keys("Lionel Messi")

emailAddress = driver.find_element(By.CSS_SELECTOR, "input[name='EmailAddress']")
emailAddress.send_keys("LionelMessi@yopmail.com")

phone = driver.find_element(By.CSS_SELECTOR, "input[name='Phone']")
phone.send_keys("9861627753")

ourCourses = driver.find_element(By.CSS_SELECTOR, "input[name='OurCourses']")
ourCourses.send_keys("Bachelor of Computer Science")
