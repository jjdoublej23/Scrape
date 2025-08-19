import sys
import time
import random
from pathlib import Path
from typing import List, Dict, Optional, Any


from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import re


SEARCH_URL = (
	"https://prs.moh.gov.sg/prs/internet/profSearch/mshowSearchSummaryByName.action?hpe=SMC"
)
# Create filename with timestamp
import time
timestamp = str(int(time.time()))
OUTPUT_FILENAME = f"smc_specialists_{timestamp}.csv"
# Enhanced anti-detection and bypass strategies
ANTI_DETECTION_MEASURES = [
    # User agent rotation
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
    
    # Additional stealth options
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
    "--disable-web-security",
    "--allow-running-insecure-content",
    "--disable-features=VizDisplayCompositor",
    "--disable-ipc-flooding-protection",
    "--disable-renderer-backgrounding",
    "--disable-background-timer-throttling",
    "--disable-backgrounding-occluded-windows",
    "--disable-client-side-phishing-detection",
    "--disable-component-extensions-with-background-pages",
    "--disable-default-apps",
    "--disable-sync",
    "--metrics-recording-only",
    "--no-first-run",
    "--safebrowsing-disable-auto-update",
    "--disable-translate",
    "--disable-logging",
    "--disable-logging-redirect",
    "--silent",
    "--log-level=3",
    "--memory-pressure-off",
    "--max_old_space_size=4096",
    "--disable-background-networking",
    "--hide-scrollbars",
    "--mute-audio",
    "--disable-extensions",
    "--disable-plugins",
    "--disable-images",
    "--disable-javascript",
    "--disable-css",
    "--disable-animations",
    "--disable-gpu"
]

# Fast stealth mode timing constants (optimized for speed)
FAST_STEALTH_TIMING = {
    "MAX_WAIT_SECONDS": 1,
    "PAGE_PAUSE_SECONDS": 0.01,
    "ROW_PAUSE_SECONDS": 0.001,
    "DETAIL_PAUSE_SECONDS": 0.01,
    "PAGE_LOAD_WAIT": 0.3,  # Reduced from 0.5
    "BETWEEN_PAGES": 0.1,   # Reduced from 0.3
    "HUMAN_DELAY_MIN": 0.05,  # Reduced from 0.1
    "HUMAN_DELAY_MAX": 0.2,   # Reduced from 0.5
    "SCROLL_FREQUENCY": 0.2,  # Reduced from 0.3
    "NAVIGATION_FREQUENCY": 0.3  # Reduced from 0.5
}

# Session management and error prevention constants
SESSION_MANAGEMENT = {
    "MAX_SESSION_TIME": 120,  # 2 minutes max per session (reduced from 5)
    "REFRESH_INTERVAL": 20,   # Refresh session every 20 pages (reduced from 50)
    "RATE_LIMIT_DELAY": 1.0,  # Delay between requests (increased from 0.5)
    "MAX_RETRIES": 3,         # Max retries per operation
    "SESSION_REFRESH_PAUSE": 3,  # Pause before refreshing session (increased from 2)
    "BROWSER_RESTART_INTERVAL": 30,  # Restart browser every 30 pages (reduced from 100)
    "MEMORY_CLEANUP_INTERVAL": 10,   # Cleanup memory every 10 pages (reduced from 25)
    "PAGE_LOAD_WAIT": 2,      # Wait longer for pages to load
    "BETWEEN_PAGES": 0.5      # Longer delay between pages
}

# Ultra-fast mode session management (more aggressive)
ULTRA_FAST_SESSION = {
    "MAX_SESSION_TIME": 90,   # 1.5 minutes max per session (reduced from 3)
    "REFRESH_INTERVAL": 15,   # Refresh session every 15 pages (reduced from 25)
    "RATE_LIMIT_DELAY": 0.8,  # Shorter delay but still respectful (increased from 0.2)
    "MAX_RETRIES": 2,         # Fewer retries for speed
    "SESSION_REFRESH_PAUSE": 2,  # Shorter pause
    "BROWSER_RESTART_INTERVAL": 25,  # Restart browser every 25 pages (reduced from 50)
    "MEMORY_CLEANUP_INTERVAL": 8,    # Cleanup memory every 8 pages (reduced from 15)
    "PAGE_LOAD_WAIT": 1.5,    # Wait longer for pages to load
    "BETWEEN_PAGES": 0.3      # Longer delay between pages
}

# Ultra-fast mode timing constants
ULTRA_FAST_TIMING = {
    "MAX_WAIT_SECONDS": 1,
    "PAGE_PAUSE_SECONDS": 0.01,
    "ROW_PAUSE_SECONDS": 0.001,
    "DETAIL_PAUSE_SECONDS": 0.01,
    "PAGE_LOAD_WAIT": 0.5,
    "BETWEEN_PAGES": 0.05
}

# Optimized timing constants for speed
MAX_WAIT_SECONDS = 2  # Reduced from 5
PAGE_PAUSE_SECONDS = 0.05  # Reduced from 0.1
ROW_PAUSE_SECONDS = 0.005  # Reduced from 0.01
DETAIL_PAUSE_SECONDS = 0.02  # Reduced from 0.05
BROWSER_OPTIMIZATIONS = [
    "--disable-gpu",
    "--no-sandbox", 
    "--window-size=1366,900",
    "--disable-dev-shm-usage",
    "--disable-images",
    "--disable-plugins", 
    "--disable-extensions",
    "--disable-animations",
    "--disable-web-security",
    "--disable-features=VizDisplayCompositor",
    "--disable-ipc-flooding-protection",
    "--disable-renderer-backgrounding",
    "--disable-background-timer-throttling",
    "--disable-backgrounding-occluded-windows",
    "--disable-client-side-phishing-detection",
    "--disable-component-extensions-with-background-pages",
    "--disable-default-apps",
    "--disable-sync",
    "--metrics-recording-only",
    "--no-first-run",
    "--safebrowsing-disable-auto-update",
    "--disable-translate",
    "--disable-logging",
    "--disable-logging-redirect",
    "--silent",
    "--log-level=3",
    "--disable-blink-features=AutomationControlled",
    "--memory-pressure-off",
    "--max_old_space_size=4096",
    "--disable-background-networking",
    "--hide-scrollbars",
    "--mute-audio"
]


def _print_progress_bar(current: int, total: int, width: int = 50) -> None:
	"""Print a simple progress bar."""
	progress = current / total if total > 0 else 0
	bar_width = int(width * progress)
	bar = "█" * bar_width + "░" * (width - bar_width)
	percentage = progress * 100
	print(f"\rProgress: [{bar}] {percentage:5.1f}% ({current}/{total})", end="", flush=True)
	if current >= total:
		print()  # New line when complete


class SMCPRSSpecialistScraper:
	def __init__(self, headless: bool = False, fast_mode: bool = False, ultra_fast: bool = False) -> None:
		chrome_options = Options()
		
		# Apply enhanced anti-detection measures
		for measure in ANTI_DETECTION_MEASURES:
			chrome_options.add_argument(measure)
		
		# Random user agent selection
		user_agents = [
			"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
			"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
			"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
			"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0",
			"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
		]
		selected_user_agent = random.choice(user_agents)
		chrome_options.add_argument(f"--user-agent={selected_user_agent}")
		
		# Additional stealth measures
		chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
		chrome_options.add_experimental_option('useAutomationExtension', False)
		chrome_options.add_argument("--disable-blink-features=AutomationControlled")
		
		if headless:
			chrome_options.add_argument("--headless=new")
		
		# Ultra-fast mode optimizations
		if ultra_fast:
			# Note: We're not disabling JavaScript/CSS here as it breaks the site
			# Instead, we'll use other optimization strategies
			chrome_options.add_argument("--disable-images")
			chrome_options.add_argument("--disable-plugins")
			chrome_options.add_argument("--disable-extensions")
			chrome_options.add_argument("--disable-animations")
			chrome_options.add_argument("--disable-web-security")
			chrome_options.add_argument("--disable-features=VizDisplayCompositor")
			chrome_options.add_argument("--disable-ipc-flooding-protection")
			chrome_options.add_argument("--disable-renderer-backgrounding")
			chrome_options.add_argument("--disable-background-timer-throttling")
			chrome_options.add_argument("--disable-backgrounding-occluded-windows")
			chrome_options.add_argument("--disable-client-side-phishing-detection")
			chrome_options.add_argument("--disable-component-extensions-with-background-pages")
			chrome_options.add_argument("--disable-default-apps")
			chrome_options.add_argument("--disable-sync")
			chrome_options.add_argument("--metrics-recording-only")
			chrome_options.add_argument("--no-first-run")
			chrome_options.add_argument("--safebrowsing-disable-auto-update")
			chrome_options.add_argument("--disable-translate")
			chrome_options.add_argument("--disable-logging")
			chrome_options.add_argument("--disable-logging-redirect")
			chrome_options.add_argument("--silent")
			chrome_options.add_argument("--log-level=3")
			chrome_options.add_argument("--disable-blink-features=AutomationControlled")
			chrome_options.add_argument("--memory-pressure-off")
			chrome_options.add_argument("--max_old_space_size=4096")
			chrome_options.add_argument("--disable-background-networking")
			chrome_options.add_argument("--hide-scrollbars")
			chrome_options.add_argument("--mute-audio")

		service = Service(ChromeDriverManager().install())
		self.driver = webdriver.Chrome(service=service, options=chrome_options)
		
		# Execute stealth JavaScript to hide automation
		self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
		self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
		self.driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
		
		# Set timing based on mode
		if ultra_fast:
			self.wait = WebDriverWait(self.driver, ULTRA_FAST_TIMING["MAX_WAIT_SECONDS"])
			self.timing = ULTRA_FAST_TIMING
		else:
			self.wait = WebDriverWait(self.driver, MAX_WAIT_SECONDS)
			self.timing = {
				"MAX_WAIT_SECONDS": MAX_WAIT_SECONDS,
				"PAGE_PAUSE_SECONDS": PAGE_PAUSE_SECONDS,
				"ROW_PAUSE_SECONDS": ROW_PAUSE_SECONDS,
				"DETAIL_PAUSE_SECONDS": DETAIL_PAUSE_SECONDS,
				"PAGE_LOAD_WAIT": 1,
				"BETWEEN_PAGES": 0.1
			}
		
		self.fast_mode = fast_mode
		self.ultra_fast = ultra_fast
		
		# Session management
		self.session_start_time = time.time()
		self.pages_since_refresh = 0
		self.pages_since_restart = 0
		self.pages_since_cleanup = 0
		self.total_pages_processed = 0
		
		# Set session management based on mode
		if ultra_fast:
			self.session_config = ULTRA_FAST_SESSION
		else:
			self.session_config = SESSION_MANAGEMENT

	def open(self) -> None:
		print("Loading page...")
		self.driver.get(SEARCH_URL)
		# Simple wait for body
		time.sleep(2)

	def select_specialist_filter(self) -> None:
		print("Selecting Specialist filter...")
		# Try multiple strategies quickly
		strategies = [
			"//input[@type='radio' and contains(@value, 'Specialist')]",
			"//input[@type='checkbox' and contains(@value, 'Specialist')]",
			"//label[contains(text(), 'Specialist')]//input",
			"//input[@type='radio'][1]",  # First radio button
		]
		
		for xpath in strategies:
			try:
				elem = self.driver.find_element(By.XPATH, xpath)
				self.driver.execute_script("arguments[0].click();", elem)
				print("Specialist filter selected")
				return
			except:
				continue
		
		print("Warning: Could not find Specialist filter, continuing...")

	def accept_terms(self) -> None:
		print("Accepting terms...")
		try:
			# Find any checkbox and check it
			checkboxes = self.driver.find_elements(By.XPATH, "//input[@type='checkbox']")
			if checkboxes:
				self.driver.execute_script("arguments[0].checked = true;", checkboxes[0])
				print("Terms accepted")
			else:
				print("Warning: No checkbox found for terms")
		except Exception as e:
			print(f"Warning: Could not accept terms: {e}")

	def click_search(self) -> None:
		print("Clicking search...")
		
		# First, ensure the Specialist radio button is selected
		try:
			specialist_radio = self.driver.find_element(By.XPATH, "//input[@name='psearchParamVO.rbtnRegister' and @value='SP']")
			if not specialist_radio.is_selected():
				specialist_radio.click()
				print("  Selected Specialist radio button")
		except Exception as e:
			print(f"  Warning: Could not select Specialist radio: {e}")
		
		# Ensure terms checkbox is checked
		try:
			terms_checkbox = self.driver.find_element(By.ID, "istermConditions")
			if not terms_checkbox.is_selected():
				terms_checkbox.click()
				print("  Checked terms checkbox")
		except Exception as e:
			print(f"  Warning: Could not check terms: {e}")
		
		# Try to submit the form directly instead of clicking the button
		try:
			search_form = self.driver.find_element(By.ID, "getSearchSummary")
			
			# Set the form action to the correct URL
			self.driver.execute_script("arguments[0].action = 'mgetSearchSummaryByName.action';", search_form)
			
			# Submit the form
			search_form.submit()
			print("  Form submitted directly")
			time.sleep(10)  # Wait for results to load
			return
			
		except Exception as e:
			print(f"  Form submission failed: {e}")
		
		# Fallback: try clicking the search button
		try:
			search_button = self.driver.find_element(By.XPATH, "//button[@onclick='resubmit1();']")
			search_button.click()
			print("  Search button clicked")
			time.sleep(10)  # Wait for results to load
			return
		except Exception as e:
			print(f"  Button click failed: {e}")
		
		raise RuntimeError("Could not submit search form")

	def _debug_page_content(self) -> None:
		"""Save page content for debugging"""
		try:
			# Save page source
			page_source = self.driver.page_source
			with open("debug_page.html", "w", encoding="utf-8") as f:
				f.write(page_source)
			print("    Saved page HTML to debug_page.html")
			
			# Check for error messages
			error_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'error') or contains(text(), 'Error') or contains(text(), 'captcha') or contains(text(), 'CAPTCHA')]")
			if error_elements:
				print("    Found potential error messages:")
				for elem in error_elements:
					print(f"      {elem.text.strip()}")
			
			# Check for any form validation messages
			validation_elements = self.driver.find_elements(By.XPATH, "//*[contains(@class, 'error') or contains(@class, 'validation') or contains(@class, 'message')]")
			if validation_elements:
				print("    Found validation/error elements:")
				for elem in validation_elements:
					print(f"      {elem.text.strip()}")
					
		except Exception as e:
			print(f"    Error saving debug info: {e}")

	def _find_results_table(self):
		# Wait for results to appear and find the container with "View more details" buttons
		max_attempts = 15  # Increased attempts
		for attempt in range(max_attempts):
			print(f"  Looking for results container (attempt {attempt + 1})...")
			
			# Debug: print page title and some text to see what we're working with
			if attempt == 1:
				try:
					page_title = self.driver.title
					print(f"    Page title: {page_title}")
					
					# Look for any text that might indicate results
					body_text = self.driver.find_element(By.TAG_NAME, "body").text
					if "results" in body_text.lower() or "found" in body_text.lower() or "7391" in body_text:
						print(f"    Page contains results-related text")
					
					# Look for the specific text we expect
					if "Displaying 1 - 10 of 7391 records" in body_text:
						print(f"    Found pagination text: Displaying 1 - 10 of 7391 records")
					
					# Look for the specific onclick links we need
					view_links = self.driver.find_elements(By.XPATH, "//a[@onclick and contains(@onclick, 'viewMoreDetails')]")
					print(f"    Found {len(view_links)} 'viewMoreDetails' onclick links")
					
					if view_links:
						for i, link in enumerate(view_links[:3]):  # Show first 3
							onclick_attr = link.get_attribute("onclick")
							print(f"      Link {i+1}: onclick='{onclick_attr}'")
					
					# Check for specific text patterns
					if "AARON CHONG" in body_text or "M63533B" in body_text:
						print(f"    Page contains expected result data")
					
					# Save page content for debugging
					self._debug_page_content()
					
				except Exception as e:
					print(f"    Debug info error: {e}")
			
			# Look for the specific onclick="viewMoreDetails('...')" links
			view_links = self.driver.find_elements(By.XPATH, "//a[@onclick and contains(@onclick, 'viewMoreDetails')]")
			if len(view_links) > 0:
				print(f"  Found {len(view_links)} 'viewMoreDetails' links")
				# Return the body element as the container since these links are scattered
				return self.driver.find_element(By.TAG_NAME, "body")
			
			# If no links found, wait a bit and try again
			if attempt < max_attempts - 1:
				time.sleep(2)  # Increased wait time
		
		print("  No results found after multiple attempts")
		return None

	def _get_results_rows(self) -> List:
		container = self._find_results_table()
		if not container:
			return []
		
		# Debug: Let's see what we actually have
		print("  Debug: Looking for result rows...")
		
		# The results are actually in div elements, not tr elements
		# Look for divs that contain viewMoreDetails links, but filter out header/footer divs
		all_divs = container.find_elements(By.XPATH, ".//div[.//a[contains(@onclick, 'viewMoreDetails')]]")
		print(f"    Method 1 (all divs with viewMoreDetails): {len(all_divs)} divs")
		
		# Filter out divs that contain header text or navigation elements
		result_divs = []
		for div in all_divs:
			div_text = div.text.strip().lower()
			# Skip divs that contain header text or navigation elements
			if any(skip_text in div_text for skip_text in ['name', 'department', 'all specialist', 'family physician', 'by accessing', 'search', 'back', 'next']):
				continue
			# Skip divs that are too short (likely headers)
			if len(div_text) < 10:
				continue
			result_divs.append(div)
		
		print(f"    Method 2 (filtered result divs): {len(result_divs)} divs")
		
		if not result_divs:
			# Fallback: look in the result div specifically
			result_divs = container.find_elements(By.XPATH, ".//div[@id='result']//div[.//a[contains(@onclick, 'viewMoreDetails')]]")
			print(f"    Method 3 (result div specific): {len(result_divs)} rows")
		
		if not result_divs:
			# Last resort: look for any div elements
			all_divs = container.find_elements(By.TAG_NAME, "div")
			print(f"    Method 4 (all div elements): {len(all_divs)} divs")
			
			# Check if any of these contain viewMoreDetails links
			for i, div in enumerate(all_divs[:10]):  # Check first 10
				links = div.find_elements(By.XPATH, ".//a[contains(@onclick, 'viewMoreDetails')]")
				if links:
					print(f"      Div {i} has {len(links)} viewMoreDetails links")
			
			print("  No result divs with viewMoreDetails links found")
			return []
		
		# Each div represents one result
		print(f"  Found {len(result_divs)} result divs with 'viewMoreDetails' links")
		return result_divs

	def _click_row_view_more(self, row_element) -> bool:
		"""Click the 'View more details' link for a specific row element."""
		try:
			# Find the viewMoreDetails link within this specific row
			link = row_element.find_element(By.XPATH, ".//a[@onclick and contains(@onclick, 'viewMoreDetails')]")
			
			# Get the onclick attribute to see the registration number
			onclick_attr = link.get_attribute("onclick")
			print(f"    Clicking 'View more details': {onclick_attr}")
			
			# Verify this is the correct person by checking the medical ID in the row text
			row_text = row_element.text.strip()
			if '(' in row_text and ')' in row_text:
				expected_medical_id = row_text.split('(')[1].split(')')[0]
				if expected_medical_id in onclick_attr:
					print(f"      Verified: Row contains {expected_medical_id}, onclick targets {onclick_attr}")
				else:
					print(f"      WARNING: Row contains {expected_medical_id}, but onclick targets {onclick_attr}")
			
			# Click the link
			before_handles = set(self.driver.window_handles)
			self.driver.execute_script("arguments[0].click();", link)
			time.sleep(DETAIL_PAUSE_SECONDS)
			
			after_handles = set(self.driver.window_handles)
			opened_new_tab = len(after_handles) > len(before_handles)
			
			if opened_new_tab:
				new_handle = list(after_handles - before_handles)[0]
				self.driver.switch_to.window(new_handle)
				print(f"    Opened in new tab: {new_handle}")
			else:
				print(f"    Opened in same tab")
			
			# Return True if click succeeded (regardless of whether it opened in new tab or same tab)
			return True
			
		except Exception as e:
			print(f"    Error clicking row: {e}")
			return False

	def _extract_row_data_direct(self, row) -> Dict[str, Any]:
		"""Extract data directly from a results div without clicking 'View more details'."""
		try:
			record = {}
			
			# Get all text content from the div with proper encoding handling
			try:
				row_text = row.text.strip()
			except UnicodeEncodeError:
				# Handle encoding issues by using a safer approach
				row_text = row.get_attribute('textContent') or row.get_attribute('innerText') or ''
				row_text = row_text.strip()
			
			# Look for the viewMoreDetails link to get the medical ID
			link = row.find_element(By.XPATH, ".//a[contains(@onclick, 'viewMoreDetails')]")
			onclick_attr = link.get_attribute("onclick")
			
			# Extract medical ID from onclick attribute
			if "viewMoreDetails('" in onclick_attr and "')" in onclick_attr:
				medical_id = onclick_attr.split("viewMoreDetails('")[1].split("')")[0]
				record["Medical_ID"] = medical_id
				
				# Fast name extraction - look for the first line that looks like a name
				lines = row_text.split('\n')
				name_found = False
				
				for line in lines:
					line = line.strip()
					if not line or len(line) < 3 or len(line) > 100:
						continue
					
					# Skip lines that are clearly not names
					if any(skip_text in line.lower() for skip_text in ['name', 'department', 'all specialist', 'family physician', 'by accessing', 'search', 'back', 'next', 'view more details', 'type of register', 'medical practitioner']):
						continue
					
					# Skip lines that contain the medical ID
					if medical_id in line:
						continue
					
					# This might be the name - check if it looks like a person's name
					if any(char.isupper() for char in line) and not line.isupper():
						record["Name"] = line
						name_found = True
						break
				
				if not name_found:
					record["Name"] = "Unknown"
				
				return record
			else:
				return {}
				
		except Exception as e:
			print(f"    Error in direct extraction: {e}")
			return {}

	def _extract_detail_page(self) -> Dict[str, Any]:
		"""Extract data from the detail page, stopping at 'Tel' field."""
		record = {}
		
		try:
			# Wait for the page to load (reduced wait time)
			time.sleep(DETAIL_PAUSE_SECONDS)
			
			# Get all the text content with proper encoding handling
			try:
				all_text = self.driver.find_element(By.TAG_NAME, "body").text
			except UnicodeEncodeError:
				# Handle encoding issues by using a safer approach
				body_element = self.driver.find_element(By.TAG_NAME, "body")
				all_text = body_element.get_attribute('textContent') or body_element.get_attribute('innerText') or ''
			
			# Split text into lines and process
			lines = all_text.split('\n')
			lines = [line.strip() for line in lines if line.strip()]
			
			# Fast extraction: look for key patterns
			qualifications = []
			address_lines = []
			
			# Look for name and medical ID in header
			for line in lines:
				if "(" in line and ")" in line and any(char.isdigit() for char in line):
					parts = line.split("(")
					if len(parts) == 2:
						name = parts[0].strip()
						medical_id = parts[1].replace(")", "").strip()
						record["Name"] = name
						record["Medical_ID"] = medical_id
						break
			
			# Fast field extraction
			i = 0
			while i < len(lines) - 1:
				current_line = lines[i]
				next_line = lines[i + 1]
				
				# Skip navigation and non-header lines
				if (current_line.startswith("Government officials") or 
					current_line.startswith("Call the") or
					current_line.startswith("Singapore Medical Council") or
					current_line == "Back" or
					current_line.startswith("Map") or
					current_line.startswith("Google Map") or
					"(" in current_line and ")" in current_line):
					i += 1
					continue
				
				# Check if current line is a target field
				target_fields = [
					"Qualifications", "Type of first registration / date",
					"Type of current registration / date", "Practising Certificate Start Date",
					"Practising Certificate End Date", "Specialty / Entry date into the Register of Specialists",
					"Entry date into Register of Family Physicians", "Primary Place of Practice",
					"Department / Name of Practice Place", "Address of Place of Practice"
				]
				
				is_target_field = any(target in current_line for target in target_fields)
				
				if is_target_field:
					header = current_line.strip()
					value = next_line.strip()
					
					# Stop if we reach "Tel"
					if header == "Tel":
						break
					
					# Skip if value is empty or looks like another header
					if value and not any(target in value for target in target_fields):
						if header == "Qualifications":
							qualifications.append(value)
							# Look for additional qualification lines
							j = i + 2
							while j < len(lines):
								next_qual_line = lines[j].strip()
								if (next_qual_line and 
									not any(target in next_qual_line for target in target_fields) and
									not any(term in next_qual_line for term in ["Type of", "Practising", "Specialty", "Entry date", "Primary Place", "Department", "Address", "Tel"]) and
									(any(degree in next_qual_line for degree in ["MBBS", "MB", "M Med", "MRCP", "FRCS", "PhD", "MD", "BSc", "MSc"]) or
									 any(char.isdigit() for char in next_qual_line) or
									 any(uni in next_qual_line for uni in ["NUS", "Singapore", "United Kingdom", "Australia", "India", "U of", "University"]) or
									 len(next_qual_line) < 100)):
									qualifications.append(next_qual_line)
									j += 1
								else:
									break
							i = j - 1
						elif header == "Address of Place of Practice":
							address_lines.append(value)
							# Look for additional address lines
							j = i + 2
							while j < len(lines):
								next_addr_line = lines[j].strip()
								if (next_addr_line and 
									not any(target in next_addr_line for target in target_fields) and
									not any(nav_term in next_addr_line for nav_term in ["Tel", "Map", "Google Map", "One Map", "Secondary Place of Practice"]) and
									(any(char.isdigit() for char in next_addr_line) or
									 "Singapore" in next_addr_line or
									 len(next_addr_line) < 50)):
									address_lines.append(next_addr_line)
									j += 1
								else:
									break
							i = j - 1
						else:
							record[header] = value
					
					if header != "Address of Place of Practice":
						i += 2
					else:
						i += 1
				else:
					i += 1
			
			# Process qualifications and address into columns
			for i in range(4):
				col_name = f"Qualification_{i+1}"
				record[col_name] = qualifications[i] if i < len(qualifications) else ""
			
			for i in range(4):
				col_name = f"Address_Line_{i+1}"
				record[col_name] = address_lines[i] if i < len(address_lines) else ""
			
			return record
			
		except Exception as e:
			return {}

	def _extract_tables_key_values(self) -> Dict[str, Any]:
		"""Extract key-value pairs from tables as fallback."""
		record = {}
		try:
			tables = self.driver.find_elements(By.XPATH, "//table")
			for table in tables:
				rows = table.find_elements(By.XPATH, ".//tr")
				for row in rows:
					cells = row.find_elements(By.XPATH, ".//td")
					if len(cells) >= 2:
						key = cells[0].text.strip()
						value = cells[1].text.strip()
						if key and value and key not in record:
							clean_key = key.strip(": ")
							clean_value = value.strip(": ")
							record[clean_key] = clean_value
							print(f"      Table: {clean_key}: {clean_value}")
		except Exception as e:
			print(f"      Error extracting from tables: {e}")
		return record

	def _extract_dl_key_values(self) -> Dict[str, Any]:
		"""Extract key-value pairs from definition lists as fallback."""
		record = {}
		try:
			dls = self.driver.find_elements(By.XPATH, "//dl")
			for dl in dls:
				dts = dl.find_elements(By.XPATH, ".//dt")
				dds = dl.find_elements(By.XPATH, ".//dd")
				for i in range(min(len(dts), len(dds))):
					key = dts[i].text.strip()
					val = dds[i].text.strip()
					if key and val and key not in record:
						clean_key = key.strip(": ")
						clean_value = val.strip(": ")
						record[clean_key] = clean_value
						print(f"      DL: {clean_key}: {clean_value}")
		except Exception as e:
			print(f"      Error extracting from definition lists: {e}")
		return record

	def _return_from_detail(self, opened_new_tab: bool, original_handle: str) -> None:
		if opened_new_tab:
			try:
				self.driver.close()
				self.driver.switch_to.window(original_handle)
			except:
				self.driver.switch_to.window(original_handle)
		else:
			# Simple approach: just go back to the previous page
			try:
				print("      Returning to previous page...")
				self.driver.back()
				time.sleep(2)  # Wait for page to load
			except Exception as e:
				print(f"    Warning: Could not go back: {e}")
				# Fallback: try to navigate to search URL
				try:
					self.driver.get(SEARCH_URL)
					time.sleep(2)
					self.select_specialist_filter()
					self.accept_terms()
					self.click_search()
				except Exception as e2:
					print(f"    Critical error: Could not recover: {e2}")
		
		time.sleep(PAGE_PAUSE_SECONDS)

	def _recover_session(self, target_page: int = 1) -> bool:
		"""Recover from an invalid session by reinitializing the browser and restoring search context."""
		try:
			print(f"    Attempting to recover browser session and navigate to page {target_page}...")
			
			# Close the current driver
			try:
				self.driver.quit()
			except:
				pass
			
			# Reinitialize the browser
			chrome_options = webdriver.ChromeOptions()
			if self.fast_mode:
				chrome_options.add_argument("--headless")
				chrome_options.add_argument("--disable-images")
				chrome_options.add_argument("--disable-plugins")
				chrome_options.add_argument("--disable-extensions")
			
			service = Service(ChromeDriverManager().install())
			self.driver = webdriver.Chrome(service=service, options=chrome_options)
			self.wait = WebDriverWait(self.driver, MAX_WAIT_SECONDS)
			
			# Restore search context
			self.open()
			self.select_specialist_filter()
			self.accept_terms()
			self.click_search()
			
			# Wait for results to load
			time.sleep(3)
			
			# Navigate to the target page if it's not page 1
			if target_page > 1:
				print(f"    Navigating to page {target_page} after recovery...")
				if not self._navigate_to_page(target_page):
					print(f"    Failed to navigate to page {target_page} during recovery")
					return False
			
			print(f"    Session recovery successful, now on page {target_page}")
			return True
			
		except Exception as e:
			print(f"    Session recovery failed: {e}")
			return False

	def _handle_session_error_gracefully(self, page_index: int, row_data: dict = None) -> bool:
		"""Handle session errors gracefully without stopping the entire scrape."""
		try:
			print(f"    Session error detected, implementing graceful recovery...")
			
			# Try to refresh the session first
			if self._proactive_session_refresh():
				print(f"    Session refresh successful, continuing...")
				return True
			
			# If refresh fails, try browser restart
			if self._proactive_browser_restart():
				print(f"    Browser restart successful, continuing...")
				return True
			
			# If both fail, stop instead of continuing with basic data
			print(f"    Recovery failed, stopping...")
			return False
			
		except Exception as e:
			print(f"    Graceful recovery failed: {e}")
			return False

	def _human_like_delay(self) -> None:
		"""Add human-like random delays to avoid detection (optimized for speed)."""
		# Use fast stealth timing if available, otherwise fallback
		if hasattr(self, 'fast_stealth_mode') and self.fast_stealth_mode:
			delay = random.uniform(FAST_STEALTH_TIMING["HUMAN_DELAY_MIN"], FAST_STEALTH_TIMING["HUMAN_DELAY_MAX"])
		else:
			# Reduced random delay between 0.1 and 0.5 seconds (was 0.5-2.0)
			delay = random.uniform(0.1, 0.5)
		time.sleep(delay)

	def _human_like_scroll(self) -> None:
		"""Simulate human-like scrolling behavior (optimized for speed)."""
		try:
			# Reduced scroll amount and frequency
			scroll_amount = random.randint(-100, 100)  # Reduced from -300,300
			self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
			time.sleep(random.uniform(0.05, 0.2))  # Reduced from 0.1,0.5
		except:
			pass

	def _stealth_page_load(self) -> None:
		"""Implement stealth page loading to avoid detection (optimized for speed)."""
		try:
			# Use fast stealth timing if available
			if hasattr(self, 'fast_stealth_mode') and self.fast_stealth_mode:
				wait_time = FAST_STEALTH_TIMING["PAGE_LOAD_WAIT"]
				scroll_freq = FAST_STEALTH_TIMING["SCROLL_FREQUENCY"]
			else:
				# Wait for page to load naturally (reduced wait time)
				wait_time = self.timing["PAGE_LOAD_WAIT"] * 0.5  # Reduce by half
				scroll_freq = 0.3  # Only 30% of the time
			
			time.sleep(wait_time)
			
			# Simulate human behavior (less frequently)
			if random.random() < scroll_freq:
				self._human_like_scroll()
				self._human_like_delay()
			
		except Exception as e:
			print(f"    Stealth page load error: {e}")

	def _stealth_navigation(self) -> None:
		"""Implement stealth navigation to avoid detection (optimized for speed)."""
		try:
			# Use fast stealth timing if available
			if hasattr(self, 'fast_stealth_mode') and self.fast_stealth_mode:
				delay_freq = FAST_STEALTH_TIMING["NAVIGATION_FREQUENCY"]
				scroll_freq = FAST_STEALTH_TIMING["SCROLL_FREQUENCY"]
			else:
				delay_freq = 0.5  # Only 50% of the time
				scroll_freq = 0.2  # Only 20% of the time
			
			# Add minimal random delay before navigation
			if random.random() < delay_freq:
				self._human_like_delay()
			
			# Simulate human behavior (less frequently)
			if random.random() < scroll_freq:
				self._human_like_scroll()
			
		except Exception as e:
			print(f"    Stealth navigation error: {e}")



	def _should_refresh_session(self) -> bool:
		"""Check if we should refresh the session proactively."""
		# Refresh every N pages
		if self.pages_since_refresh >= self.session_config["REFRESH_INTERVAL"]:
			return True
		
		# Refresh if session is too old
		if time.time() - self.session_start_time >= self.session_config["MAX_SESSION_TIME"]:
			return True
		
		return False

	def _should_restart_browser(self) -> bool:
		"""Check if we should restart the browser proactively."""
		return self.pages_since_restart >= self.session_config["BROWSER_RESTART_INTERVAL"]

	def _should_cleanup_memory(self) -> bool:
		"""Check if we should cleanup memory."""
		return self.pages_since_cleanup >= self.session_config["MEMORY_CLEANUP_INTERVAL"]

	def _proactive_session_refresh(self) -> bool:
		"""Proactively refresh the session to prevent errors."""
		try:
			print("    Proactively refreshing session...")
			
			# Navigate back to search page
			self.driver.get(SEARCH_URL)
			time.sleep(self.session_config["SESSION_REFRESH_PAUSE"])
			
			# Re-establish search context
			self.select_specialist_filter()
			self.accept_terms()
			self.click_search()
			
			# Wait for results
			time.sleep(self.timing["PAGE_LOAD_WAIT"])
			
			# Reset counters
			self.pages_since_refresh = 0
			self.session_start_time = time.time()
			
			print("    Session refresh completed successfully")
			return True
			
		except Exception as e:
			print(f"    Session refresh failed: {e}")
			return False

	def _proactive_browser_restart(self) -> bool:
		"""Proactively restart the browser to prevent memory issues."""
		try:
			print("    Proactively restarting browser...")
			
			# Save current page number
			current_page, _ = self._get_current_page_info()
			
			# Close current driver
			self.driver.quit()
			
			# Reinitialize browser
			chrome_options = Options()
			for optimization in BROWSER_OPTIMIZATIONS:
				chrome_options.add_argument(optimization)
			
			if self.ultra_fast:
				chrome_options.add_argument("--headless=new")
				# Add ultra-fast optimizations
				chrome_options.add_argument("--disable-javascript")
				chrome_options.add_argument("--disable-css")
				# ... other ultra-fast options
			
			service = Service(ChromeDriverManager().install())
			self.driver = webdriver.Chrome(service=service, options=chrome_options)
			
			# Restore search context
			self.open()
			self.select_specialist_filter()
			self.accept_terms()
			self.click_search()
			
			# Navigate to current page
			if current_page > 1:
				self._navigate_to_page(current_page)
			
			# Reset counters
			self.pages_since_restart = 0
			self.session_start_time = time.time()
			
			print("    Browser restart completed successfully")
			return True
			
		except Exception as e:
			print(f"    Browser restart failed: {e}")
			return False

	def _cleanup_memory(self) -> None:
		"""Clean up memory to prevent browser slowdowns."""
		try:
			# Clear browser cache and cookies
			self.driver.delete_all_cookies()
			
			# Execute JavaScript to clear memory
			self.driver.execute_script("window.localStorage.clear();")
			self.driver.execute_script("window.sessionStorage.clear();")
			
			# Force garbage collection if available
			try:
				self.driver.execute_script("if (window.gc) { window.gc(); }")
			except:
				pass
			
			self.pages_since_cleanup = 0
			print("    Memory cleanup completed")
			
		except Exception as e:
			print(f"    Memory cleanup failed: {e}")

	def _rate_limit(self) -> None:
		"""Apply rate limiting to prevent overwhelming the server."""
		time.sleep(self.session_config["RATE_LIMIT_DELAY"])

	def _get_current_page_info(self) -> tuple[int, int]:
		"""Get current page number and total pages from pagination display."""
		try:
			# Look for pagination text like "Displaying 1 - 10 of 7391 records"
			body_text = self.driver.find_element(By.TAG_NAME, "body").text
			
			# Try to find the pagination pattern
			import re
			pattern = r"Displaying (\d+) - (\d+) of (\d+) records"
			match = re.search(pattern, body_text)
			
			if match:
				start_record = int(match.group(1))
				end_record = int(match.group(2))
				total_records = int(match.group(3))
				
				# Calculate current page (assuming 10 records per page)
				records_per_page = 10
				current_page = ((start_record - 1) // records_per_page) + 1
				total_pages = (total_records + records_per_page - 1) // records_per_page
				
				print(f"    Pagination info: Page {current_page} of {total_pages} (Records {start_record}-{end_record} of {total_records})")
				return current_page, total_pages
			else:
				print("    Could not find pagination pattern in page text")
				print(f"    DEBUG: Body text preview: {body_text[:200]}...")
				
				# Try alternative patterns
				alt_patterns = [
					r"Page (\d+) of (\d+)",
					r"(\d+) of (\d+) pages",
					r"Showing (\d+) - (\d+) of (\d+)",
					r"(\d+) to (\d+) of (\d+)"
				]
				
				for pattern in alt_patterns:
					match = re.search(pattern, body_text)
					if match:
						if len(match.groups()) == 2:
							current_page = int(match.group(1))
							total_pages = int(match.group(2))
							print(f"    Alternative pattern found: Page {current_page} of {total_pages}")
							return current_page, total_pages
						elif len(match.groups()) == 3:
							start_record = int(match.group(1))
							end_record = int(match.group(2))
							total_records = int(match.group(3))
							records_per_page = 10
							current_page = ((start_record - 1) // records_per_page) + 1
							total_pages = (total_records + records_per_page - 1) // records_per_page
							print(f"    Alternative pattern found: Page {current_page} of {total_pages}")
							return current_page, total_pages
				
				print(f"    No pagination patterns found")
				return 1, 1
				
		except Exception as e:
			print(f"    Error getting page info: {e}")
			return 1, 1

	def _navigate_to_page(self, target_page: int) -> bool:
		"""Navigate directly to a specific page number."""
		try:
			if target_page == 1:
				# For page 1, just refresh the search results
				self.driver.refresh()
				time.sleep(1)  # Reduced from 3
				return True
			
			# Execute the JavaScript function to go to the specific page
			script = f"gotoPageDEFAULT({target_page})"
			self.driver.execute_script(script)
			
			# Wait for page to load (reduced wait time)
			time.sleep(1)  # Reduced from 3
			
			# Quick verification we're on the correct page
			results_found = self._find_results_table()
			if results_found:
				rows = self._get_results_rows()
				if rows:
					return True
			
			return False
				
		except Exception as e:
			return False

	def _click_next_page(self) -> bool:
		"""Click the next page button and wait for results to load."""
		try:
			print("    Attempting to navigate to next page...")
			print(f"    DEBUG: Current URL: {self.driver.current_url}")
			
			# Get current page info before attempting navigation
			current_page, total_pages = self._get_current_page_info()
			print(f"    DEBUG: Currently on page {current_page} of {total_pages}")
			
			# Look for Next button with multiple strategies
			next_button = None
			
			# Strategy 1: Look for Next button by text (more flexible)
			next_buttons = self.driver.find_elements(By.XPATH, "//a[contains(text(), 'Next') or contains(text(), 'next') or contains(text(), '>') or contains(text(), '»')]")
			print(f"    Found {len(next_buttons)} buttons with Next/next/>/» text")
			for i, btn in enumerate(next_buttons):
				print(f"    DEBUG: Button {i+1}: '{btn.text}' -> href: {btn.get_attribute('href')} -> onclick: {btn.get_attribute('onclick')}")
				btn_text = btn.text.strip().lower()
				if any(keyword in btn_text for keyword in ['next', '>', '»', 'forward']):
					next_button = btn
					print(f"    Selected Next button: '{btn.text}'")
					break
			
			# Strategy 2: Look for Next button with gotoPageDEFAULT in href
			if not next_button:
				next_buttons = self.driver.find_elements(By.XPATH, "//a[contains(@href, 'gotoPageDEFAULT')]")
				print(f"    Found {len(next_buttons)} buttons with gotoPageDEFAULT in href")
				for i, btn in enumerate(next_buttons):
					href = btn.get_attribute('href') or ''
					print(f"    DEBUG: Href button {i+1}: '{btn.text}' -> {href}")
					if 'gotoPageDEFAULT' in href:
						# Check if this looks like a next page link
						btn_text = btn.text.strip().lower()
						if any(keyword in btn_text for keyword in ['next', '>', '»', 'forward']) or '>' in btn_text:
							next_button = btn
							print(f"    Selected Next button with href: '{btn.text}' -> {href}")
							break
			
			# Strategy 3: Look for Next button with onclick
			if not next_button:
				next_buttons = self.driver.find_elements(By.XPATH, "//a[contains(@onclick, 'gotoPageDEFAULT')]")
				print(f"    Found {len(next_buttons)} buttons with gotoPageDEFAULT in onclick")
				for i, btn in enumerate(next_buttons):
					onclick = btn.get_attribute('onclick') or ''
					print(f"    DEBUG: Onclick button {i+1}: '{btn.text}' -> {onclick}")
					if 'gotoPageDEFAULT' in onclick:
						btn_text = btn.text.strip().lower()
						if any(keyword in btn_text for keyword in ['next', '>', '»', 'forward']) or '>' in btn_text:
							next_button = btn
							print(f"    Selected Next button with onclick: '{btn.text}' -> {onclick}")
							break
			
			# Strategy 4: Look for any link that might be the next page
			if not next_button:
				all_links = self.driver.find_elements(By.TAG_NAME, "a")
				print(f"    Found {len(all_links)} total links on page")
				print(f"    DEBUG: Checking all links for next page indicators...")
				for i, link in enumerate(all_links[:20]):  # Only check first 20 to avoid spam
					href = link.get_attribute('href') or ''
					onclick = link.get_attribute('onclick') or ''
					text = link.text.strip()
					
					# Check if this looks like a next page link
					if (('gotoPageDEFAULT' in href or 'gotoPageDEFAULT' in onclick) and
						any(keyword in text.lower() for keyword in ['next', '>', '»', 'forward'])):
						next_button = link
						print(f"    Selected Next button from all links: '{text}' -> href: {href}, onclick: {onclick}")
						break
					
					# Debug: Show links with gotoPageDEFAULT
					if 'gotoPageDEFAULT' in href or 'gotoPageDEFAULT' in onclick:
						print(f"    DEBUG: Link {i+1} with gotoPageDEFAULT: '{text}' -> href: {href}, onclick: {onclick}")
			
			# Strategy 5: Look for any link with gotoPageDEFAULT and extract the next page number
			if not next_button:
				all_links = self.driver.find_elements(By.TAG_NAME, "a")
				print(f"    Strategy 5: Looking for any gotoPageDEFAULT link...")
				for i, link in enumerate(all_links):
					href = link.get_attribute('href') or ''
					onclick = link.get_attribute('onclick') or ''
					
					if 'gotoPageDEFAULT' in href:
						try:
							next_page_num = href.split('gotoPageDEFAULT(')[1].split(')')[0]
							current_page, total_pages = self._get_current_page_info()
							print(f"    DEBUG: Found gotoPageDEFAULT({next_page_num}) in href")
							if int(next_page_num) == current_page + 1:
								next_button = link
								print(f"    Selected Next button by page number: '{link.text}' -> {href} (page {next_page_num})")
								break
						except:
							continue
					
					elif 'gotoPageDEFAULT' in onclick:
						try:
							next_page_num = onclick.split('gotoPageDEFAULT(')[1].split(')')[0]
							current_page, total_pages = self._get_current_page_info()
							print(f"    DEBUG: Found gotoPageDEFAULT({next_page_num}) in onclick")
							if int(next_page_num) == current_page + 1:
								next_button = link
								print(f"    Selected Next button by page number: '{link.text}' -> {onclick} (page {next_page_num})")
								break
						except:
							continue
			
			if not next_button:
				print("    No Next button found")
				print(f"    DEBUG: This is why navigation failed!")
				print(f"    DEBUG: Current page info:")
				current_page, total_pages = self._get_current_page_info()
				print(f"    DEBUG: - Current page: {current_page}")
				print(f"    DEBUG: - Total pages: {total_pages}")
				print(f"    DEBUG: - Can go to next page: {current_page < total_pages}")
				print(f"    DEBUG: Page source preview:")
				try:
					page_source = self.driver.page_source
					# Look for any pagination-related text
					if 'gotoPageDEFAULT' in page_source:
						print(f"    DEBUG: Found 'gotoPageDEFAULT' in page source")
					if 'Next' in page_source or 'next' in page_source:
						print(f"    DEBUG: Found 'Next' text in page source")
					if 'Page' in page_source:
						print(f"    DEBUG: Found 'Page' text in page source")
					
					# Show all links on the page for debugging
					all_links = self.driver.find_elements(By.TAG_NAME, "a")
					print(f"    DEBUG: Total links on page: {len(all_links)}")
					print(f"    DEBUG: First 10 links:")
					for i, link in enumerate(all_links[:10]):
						text = link.text.strip()
						href = link.get_attribute('href') or ''
						onclick = link.get_attribute('onclick') or ''
						if text or href or onclick:
							print(f"    DEBUG: Link {i+1}: '{text}' -> href: {href}, onclick: {onclick}")
					
					# Try fallback navigation using JavaScript
					print(f"    DEBUG: Attempting fallback navigation...")
					current_page, total_pages = self._get_current_page_info()
					if current_page < total_pages:
						next_page = current_page + 1
						print(f"    DEBUG: Trying to navigate directly to page {next_page} using JavaScript...")
						try:
							script = f"gotoPageDEFAULT({next_page})"
							self.driver.execute_script(script)
							time.sleep(1)
							
							# Verify navigation worked
							new_page, _ = self._get_current_page_info()
							if new_page == next_page:
								print(f"    DEBUG: Fallback navigation successful! Now on page {new_page}")
								return True
							else:
								print(f"    DEBUG: Fallback navigation failed. Expected page {next_page}, got {new_page}")
						except Exception as fallback_error:
							print(f"    DEBUG: Fallback navigation error: {fallback_error}")
					else:
						print(f"    DEBUG: Already on last page ({current_page}/{total_pages})")
					
				except Exception as e:
					print(f"    DEBUG: Could not analyze page source: {e}")
				return False
			
			print(f"    Next button found: '{next_button.text}'")
			print(f"    Next button href: {next_button.get_attribute('href')}")
			print(f"    Next button onclick: {next_button.get_attribute('onclick')}")
			
			# Try to click the button first
			try:
				print("    Attempting to click Next button...")
				print(f"    DEBUG: Before click - URL: {self.driver.current_url}")
				print(f"    DEBUG: Before click - Page title: {self.driver.title}")
				print(f"    DEBUG: Next button text: '{next_button.text}'")
				print(f"    DEBUG: Next button href: {next_button.get_attribute('href')}")
				print(f"    DEBUG: Next button onclick: {next_button.get_attribute('onclick')}")
				
				# Check if button is clickable
				if not next_button.is_enabled():
					print(f"    DEBUG: Next button is not enabled!")
					return False
				
				if not next_button.is_displayed():
					print(f"    DEBUG: Next button is not displayed!")
					return False
				
				next_button.click()
				print("    Successfully clicked Next button")
				
				print(f"    DEBUG: After click - URL: {self.driver.current_url}")
				print(f"    DEBUG: After click - Page title: {self.driver.title}")
				
			except Exception as click_error:
				print(f"    Click failed: {click_error}")
				print(f"    DEBUG: Click error details: {type(click_error).__name__}: {str(click_error)}")
				
				# Extract the next page number and execute JavaScript
				href = next_button.get_attribute('href')
				onclick = next_button.get_attribute('onclick')
				
				if href and 'gotoPageDEFAULT' in href:
					try:
						next_page_num = href.split('gotoPageDEFAULT(')[1].split(')')[0]
						script = f"gotoPageDEFAULT({next_page_num})"
						print(f"    Executing JavaScript: {script}")
						print(f"    DEBUG: Before JavaScript - URL: {self.driver.current_url}")
						print(f"    DEBUG: Before JavaScript - Page title: {self.driver.title}")
						
						# Try to execute the JavaScript
						result = self.driver.execute_script(script)
						print(f"    JavaScript executed successfully, result: {result}")
						print(f"    DEBUG: After JavaScript - URL: {self.driver.current_url}")
						print(f"    DEBUG: After JavaScript - Page title: {self.driver.title}")
						
					except Exception as js_error:
						print(f"    JavaScript execution failed: {js_error}")
						print(f"    DEBUG: JavaScript error details: {type(js_error).__name__}: {str(js_error)}")
						return False
				elif onclick and 'gotoPageDEFAULT' in onclick:
					try:
						next_page_num = onclick.split('gotoPageDEFAULT(')[1].split(')')[0]
						script = f"gotoPageDEFAULT({next_page_num})"
						print(f"    Executing JavaScript: {script}")
						print(f"    DEBUG: Before JavaScript - URL: {self.driver.current_url}")
						print(f"    DEBUG: Before JavaScript - Page title: {self.driver.title}")
						
						# Try to execute the JavaScript
						result = self.driver.execute_script(script)
						print(f"    JavaScript executed successfully, result: {result}")
						print(f"    DEBUG: After JavaScript - URL: {self.driver.current_url}")
						print(f"    DEBUG: After JavaScript - Page title: {self.driver.title}")
						
					except Exception as js_error:
						print(f"    JavaScript execution failed: {js_error}")
						print(f"    DEBUG: JavaScript error details: {type(js_error).__name__}: {str(js_error)}")
						return False
				else:
					print("    No gotoPageDEFAULT found in href or onclick")
					return False
			
			# Wait for page to load (reduced wait time)
			time.sleep(1)  # Reduced from 3
			
			# Quick verification that navigation worked
			print(f"    DEBUG: Verifying navigation worked...")
			print(f"    DEBUG: After 1 second wait - URL: {self.driver.current_url}")
			print(f"    DEBUG: After 1 second wait - Page title: {self.driver.title}")
			
			# Wait a bit more for the page to fully load
			time.sleep(2)
			
			# Check if we actually moved to a new page
			new_current_page, new_total_pages = self._get_current_page_info()
			print(f"    DEBUG: Page after navigation: {new_current_page} (was: {current_page})")
			print(f"    DEBUG: URL after navigation: {self.driver.current_url}")
			print(f"    DEBUG: Page title after navigation: {self.driver.title}")
			
			# Check if URL or title actually changed
			url_changed = self.driver.current_url != "https://prs.moh.gov.sg/prs/internet/profSearch/mshowSearchSummaryByName.action?hpe=SMC"
			title_changed = self.driver.title != "Professionals Search"
			print(f"    DEBUG: URL changed: {url_changed}")
			print(f"    DEBUG: Title changed from 'Professionals Search': {title_changed}")
			
			# Verify we actually moved to a new page
			if new_current_page == current_page:
				print(f"    DEBUG: Page number didn't change, navigation may have failed")
				# Try to wait a bit more and check again
				time.sleep(3)
				new_current_page, new_total_pages = self._get_current_page_info()
				print(f"    DEBUG: Page after additional wait: {new_current_page}")
				print(f"    DEBUG: URL after additional wait: {self.driver.current_url}")
				
				if new_current_page == current_page:
					print(f"    DEBUG: Page still hasn't changed, navigation failed")
					return False
			
			# Now verify the results table is found
			results_found = self._find_results_table()
			if results_found:
				rows = self._get_results_rows()
				if rows:
					print("    Navigation verification successful - results table found with rows")
					print(f"    DEBUG: Found {len(rows)} rows after navigation")
					print(f"    DEBUG: Successfully navigated to page {new_current_page}")
					return True
				else:
					print("    Navigation verification failed - no rows found")
					print(f"    DEBUG: Results table found but no rows - navigation may have failed")
			else:
				print("    Navigation verification failed - no results table found")
				print(f"    DEBUG: No results table found - navigation definitely failed")
				
				# Debug: Show what the page looks like
				print(f"    DEBUG: Page source preview when navigation failed:")
				try:
					page_source = self.driver.page_source
					if 'gotoPageDEFAULT' in page_source:
						print(f"    DEBUG: Found 'gotoPageDEFAULT' in page source")
					if 'Next' in page_source or 'next' in page_source:
						print(f"    DEBUG: Found 'Next' text in page source")
					if 'Page' in page_source:
						print(f"    DEBUG: Found 'Page' text in page source")
					if 'Professionals Search' in page_source:
						print(f"    DEBUG: Found 'Professionals Search' in page source")
					if 'No results found' in page_source:
						print(f"    DEBUG: Found 'No results found' in page source")
					
					# Show first 500 characters of page source
					print(f"    DEBUG: Page source preview (first 500 chars): {page_source[:500]}")
				except Exception as e:
					print(f"    DEBUG: Could not analyze page source: {e}")
			
			return False
			
		except Exception as e:
			print(f"    Error navigating to next page: {e}")
			return False

	def scrape_all(self, max_pages: Optional[int] = None, max_people: Optional[int] = None, start_page: int = 1, end_page: Optional[int] = None) -> List[Dict[str, Any]]:
		records: List[Dict[str, Any]] = []
		page_index = 1  # Start counting from 1 for pages processed
		consecutive_failures = 0
		max_consecutive_failures = 3
		
		# Track processed pages to prevent duplicates
		processed_pages = set()
		
		# Start with the first page
		print(f"Starting scraping from page 1...")
		self.open()
		self.select_specialist_filter()
		self.accept_terms()
		self.click_search()
		
		# Get initial page count
		time.sleep(3)
		current_page, total_pages = self._get_current_page_info()
		print(f"Total pages available: {total_pages}")
		
		# Validate max_pages if specified
		if max_pages and max_pages > total_pages:
			print(f"Warning: Requested {max_pages} pages but only {total_pages} are available")
			max_pages = total_pages
		
		while True:
			try:
				# Get current page information before processing
				current_page, total_pages = self._get_current_page_info()
				
				print(f"\n{'='*60}")
				print(f"LOOP ITERATION - Page Index: {page_index}, Current Page: {current_page}")
				print(f"Max Pages: {max_pages}, Total Available: {total_pages}")
				print(f"DEBUG: Starting new loop iteration")
				print(f"DEBUG: page_index = {page_index}, current_page = {current_page}")
				print(f"{'='*60}")
				
				# Check if we've already processed this page
				if current_page in processed_pages:
					print(f"Warning: Page {current_page} already processed, skipping to avoid duplicates")
					# Try to navigate to next page
					if not self._click_next_page():
						print(f"Could not navigate to next page. Stopping.")
						break
					page_index += 1
					continue
				
				# Check if we've reached the maximum pages limit
				if max_pages and page_index > max_pages:
					print(f"Reached maximum pages limit ({max_pages}), stopping...")
					break
				
				# Check if we've reached the last page
				if current_page >= total_pages:
					print(f"Reached last page ({total_pages}), stopping...")
					break
				
				# Add current page to processed set
				processed_pages.add(current_page)
				
				# Proactive session management - check if we need to refresh/restart
				if self._should_refresh_session():
					print(f"\nProactive session refresh at page {current_page}...")
					if not self._proactive_session_refresh():
						print("Session refresh failed, attempting browser restart...")
						if not self._proactive_browser_restart():
							print("Browser restart failed, but continuing with basic extraction...")
							# Continue with basic data extraction instead of stopping
				
				if self._should_restart_browser():
					print(f"\nProactive browser restart at page {current_page}...")
					if not self._proactive_browser_restart():
						print("Browser restart failed, but continuing with basic extraction...")
						# Continue with basic data extraction instead of stopping
				
				if self._should_cleanup_memory():
					print(f"\nProactive memory cleanup at page {current_page}...")
					self._cleanup_memory()
				
				# Use stealth page loading
				self._stealth_page_load()
				
				# Show progress
				if max_pages:
					progress = (page_index / max_pages) * 100
					_print_progress_bar(page_index, max_pages)
					print(f"Page {page_index}/{max_pages} (Currently on page {current_page} of {total_pages})")
				else:
					progress = (page_index / total_pages) * 100
					_print_progress_bar(page_index, total_pages)
					print(f"Page {page_index} (Currently on page {current_page} of {total_pages})")
				

				
				# Get the results for this page
				rows = self._get_results_rows()
				
				if not rows:
					print(f"No results found on page {current_page}")
					consecutive_failures += 1
					if consecutive_failures >= max_consecutive_failures:
						print(f"Too many consecutive failures ({consecutive_failures}), stopping...")
						break
					continue
				
				# Reset failure counter on success
				consecutive_failures = 0
				
				print(f"Found {len(rows)} results on page {current_page}")
				
				# Debug: Show what rows we found
				print(f"DEBUG: Row details for page {current_page}:")
				for i, row in enumerate(rows[:5]):  # Show first 5 rows
					row_text = row.text.strip()[:100] if row.text else "No text"
					print(f"DEBUG: Row {i+1}: {row_text}")
				
				# Limit the number of people processed on this page
				people_to_process = len(rows)
				if max_people and max_people < len(rows):
					people_to_process = max_people
					print(f"Limiting to {max_people} people for testing")
				
				page_records = []  # Store records for this page
				
				# Get fresh results ONCE per page, not per row
				print(f"DEBUG: Processing {people_to_process} entries on page {current_page}")
				print(f"DEBUG: Total rows found: {len(rows)}")
				
				for row_idx in range(people_to_process):
					try:
						print(f"  Processing row {row_idx + 1}/{people_to_process}")
						
						# Apply rate limiting between requests
						self._rate_limit()
						
						# Use the rows we already got for this page, don't refresh
						if row_idx >= len(rows):
							print(f"    Row index {row_idx} out of bounds")
							continue
						
						current_row = rows[row_idx]
						print(f"    DEBUG: Processing row {row_idx + 1} with text: {current_row.text[:100]}...")
						
						# Start with direct extraction for basic info (name, medical ID)
						basic_record = self._extract_row_data_direct(current_row)
						
						if basic_record and basic_record.get("Name") and basic_record.get("Medical_ID"):
							print(f"    DEBUG: Basic record extracted - Name: {basic_record.get('Name')}, Medical_ID: {basic_record.get('Medical_ID')}")
							
							# Now get detailed information from the detail page
							try:
								# Click the current row to open detail page
								opened_new_tab = self._click_row_view_more(current_row)
								
								if opened_new_tab:
									detail_record = self._extract_detail_page()
									
									# Merge basic and detail information
									record = {**basic_record, **detail_record}
									record["page_number"] = current_page
									record["row_index"] = row_idx + 1
									record["extraction_method"] = "hybrid"
									page_records.append(record)
									
									print(f"    Record {len(page_records)} added (hybrid): {record.get('Name', 'Unknown')} - {record.get('Medical_ID', 'Unknown')}")
									
									# Return from detail page
									self._return_from_detail(opened_new_tab, self.driver.current_window_handle)
								else:
									print(f"    Failed to click row, skipping this entry...")
									continue
						
							except Exception as detail_error:
								print(f"    Error getting detail page: {detail_error}")
								
								# Check if it's a session error and try to recover
								if "invalid session id" in str(detail_error).lower():
									print(f"    Session error detected, implementing graceful recovery...")
									if self._handle_session_error_gracefully(current_page, basic_record):
										print(f"    Session recovered, retrying detail page...")
										try:
											# Try to get the detail page again
											opened_new_tab = self._click_row_view_more(current_row)
											if opened_new_tab:
												detail_record = self._extract_detail_page()
												record = {**basic_record, **detail_record}
												record["page_number"] = current_page
												record["row_index"] = row_idx + 1
												record["extraction_method"] = "hybrid_recovered"
												page_records.append(record)
												print(f"    Record {len(page_records)} added (hybrid recovered): {record.get('Name', 'Unknown')} - {record.get('Medical_ID', 'Unknown')}")
												self._return_from_detail(opened_new_tab, self.driver.current_window_handle)
												continue
										except Exception as retry_error:
											print(f"    Retry failed: {retry_error}")
									
									print(f"    Detail page extraction failed after recovery, skipping this entry...")
									continue
								else:
									print(f"    Detail page extraction failed, skipping this entry...")
									continue
						
						else:
							print(f"    Direct extraction failed for row {row_idx + 1}, skipping")
							print(f"    DEBUG: Basic record: {basic_record}")
							continue
						
					except Exception as e:
						print(f"  Error processing row {row_idx + 1}: {e}")
						continue
				
				# Add all records from this page to the main records list
				records.extend(page_records)
				print(f"Completed page {current_page}. Total records collected: {len(records)}")
				print(f"DEBUG: Page {current_page} completed with {len(page_records)} records")
				print(f"DEBUG: Total records so far: {len(records)}")
				print(f"DEBUG: About to check if we should continue to next page...")
				
				# Update session management counters
				self.pages_since_refresh += 1
				self.pages_since_restart += 1
				self.pages_since_cleanup += 1
				self.total_pages_processed += 1
				
				# Check if we should continue to next page
				print(f"DEBUG: Checking loop continuation...")
				print(f"DEBUG: max_pages = {max_pages}, page_index = {page_index}")
				print(f"DEBUG: current_page = {current_page}, total_pages = {total_pages}")
				
				if max_pages and page_index >= max_pages:
					print(f"Reached maximum pages limit ({max_pages}), stopping...")
					break
				elif current_page >= total_pages:
					print(f"Reached last page ({total_pages}), stopping...")
					break
				else:
					print(f"Continuing to next page...")
				
				print(f"DEBUG: About to attempt navigation to next page...")
				
				# Try to navigate to next page using the Next button
				print(f"Attempting to navigate to next page from {current_page}...")
				print(f"Current page before navigation: {current_page}")
				print(f"DEBUG: About to call _click_next_page()...")
				
				if not self._click_next_page():
					print(f"Could not navigate to next page. Stopping.")
					break
				
				print(f"DEBUG: _click_next_page() returned True - navigation successful!")
				
				# Move to next page
				page_index += 1
				
				# Get the actual page number after navigation
				new_current_page, _ = self._get_current_page_info()
				
				# Manual page tracking since automatic detection is unreliable
				if new_current_page > current_page:
					# Page detection worked, use the detected page
					current_page = new_current_page
					print(f"DEBUG: Page detection successful: {new_current_page}")
				else:
					# Page detection failed, manually increment
					current_page += 1
					print(f"DEBUG: Page detection failed, manually incrementing to {current_page}")
				
				print(f"DEBUG: Updated page_index to {page_index}")
				print(f"DEBUG: Updated current_page to {current_page}")
				print(f"DEBUG: Detected new page number: {new_current_page}")
				
				# Use stealth navigation
				self._stealth_navigation()
				
				# Wait a bit for the page to load
				time.sleep(1.0)  # Increased wait time for page load
				
				# Verify we actually moved to a new page (already done in _click_next_page)
				print(f"DEBUG: Navigation verification completed in _click_next_page")
				print(f"DEBUG: Current page is now: {current_page}")
				
				# Continue the loop - this is crucial!
				print(f"End of loop iteration {page_index}. Moving to next page...")
				print(f"Next page index will be: {page_index + 1}")
				print(f"DEBUG: About to continue loop...")
				print(f"DEBUG: Current page after navigation: {current_page}")
				print(f"DEBUG: Page index after increment: {page_index}")
				print(f"DEBUG: Will continue to next iteration...")
				continue
				
			except Exception as e:
				print(f"Error in main loop iteration: {e}")
				print("Attempting to continue to next page...")
				
				# Try to continue to next page
				if not self._click_next_page():
					print(f"Could not navigate to next page after error. Stopping.")
					break
				
				page_index += 1
				
				# Get the actual page number after navigation
				new_current_page, _ = self._get_current_page_info()
				
				# Manual page tracking since automatic detection is unreliable
				if new_current_page > current_page:
					# Page detection worked, use the detected page
					current_page = new_current_page
					print(f"DEBUG: Page detection successful: {new_current_page}")
				else:
					# Page detection failed, manually increment
					current_page += 1
					print(f"DEBUG: Page detection failed, manually incrementing to {current_page}")
				
				continue
		
		print(f"Scraping completed. Total records: {len(records)} from {page_index} pages")
		print(f"DEBUG: Loop exited. Final state:")
		print(f"DEBUG: - page_index: {page_index}")
		print(f"DEBUG: - current_page: {current_page if 'current_page' in locals() else 'N/A'}")
		print(f"DEBUG: - max_pages: {max_pages}")
		print(f"DEBUG: - total_pages: {total_pages if 'total_pages' in locals() else 'N/A'}")
		print(f"DEBUG: - records collected: {len(records)}")
		return records

	def close(self) -> None:
		try:
			self.driver.quit()
		except:
			pass


def save_records_csv(records: List[Dict[str, Any]], output_path: Path) -> None:
	if not records:
		print("No records to save.")
		return
	frame = pd.DataFrame(records)
	frame.to_csv(output_path, index=False, encoding="utf-8-sig")
	print(f"Saved {len(records)} records to {output_path}")


def _find_last_processed_page() -> int:
	"""Find the last processed page from existing CSV files."""
	try:
		import glob
		import os
		
		# Look for existing CSV files in the current directory
		csv_files = glob.glob("smc_specialists_*.csv")
		if not csv_files:
			return 1
		
		# Find the most recent file
		latest_file = max(csv_files, key=os.path.getctime)
		
		# Read the CSV to find the highest page number
		df = pd.read_csv(latest_file)
		if 'page_number' in df.columns:
			max_page = df['page_number'].max()
			print(f"Found existing data file: {latest_file}")
			print(f"Last processed page: {max_page}")
			return max_page
		else:
			return 1
			
	except Exception as e:
		print(f"Could not determine last processed page: {e}")
		return 1


def _parse_session_config(argv: List[str]) -> dict:
	"""Parse custom session management configuration from command line."""
	config = {}
	
	for arg in argv:
		if arg.startswith("--session-refresh="):
			try:
				config["REFRESH_INTERVAL"] = int(arg.split("=", 1)[1])
			except:
				pass
		elif arg.startswith("--browser-restart="):
			try:
				config["BROWSER_RESTART_INTERVAL"] = int(arg.split("=", 1)[1])
			except:
				pass
		elif arg.startswith("--memory-cleanup="):
			try:
				config["MEMORY_CLEANUP_INTERVAL"] = int(arg.split("=", 1)[1])
			except:
				pass
		elif arg.startswith("--rate-limit="):
			try:
				config["RATE_LIMIT_DELAY"] = float(arg.split("=", 1)[1])
			except:
				pass
	
	return config


def _parse_start_page(argv: List[str]) -> int:
	for arg in argv:
		if arg.startswith("--start-page="):
			try:
				value = arg.split("=", 1)[1]
				if value.lower() == "last" or value.lower() == "continue":
					return -1  # Special value to indicate resume from last
				elif value.lower() == "random":
					return random.randint(1, 100)  # Random page between 1-100
				else:
					return int(value)
			except:
				return 1
	return 1


def _parse_end_page(argv: List[str]) -> Optional[int]:
	for arg in argv:
		if arg.startswith("--end-page="):
			try:
				value = arg.split("=", 1)[1]
				if value.lower() == "all":
					return None  # No limit
				return int(value)
			except:
				return None
	return None


def _parse_page_range(argv: List[str]) -> tuple[int, Optional[int]]:
	"""Parse page range from command line arguments."""
	start_page = _parse_start_page(argv)
	end_page = _parse_end_page(argv)
	
	return start_page, end_page


def _parse_max_pages(argv: List[str]) -> Optional[int]:
	for arg in argv:
		if arg.startswith("--max-pages="):
			try:
				value = arg.split("=", 1)[1]
				if value.lower() == "all":
					return None  # No limit
				return int(value)
			except:
				return None
	return None


def _parse_max_people(argv: List[str]) -> Optional[int]:
	for arg in argv:
		if arg.startswith("--max-people="):
			try:
				value = arg.split("=", 1)[1]
				if value.lower() == "all":
					return None  # No limit
				return int(value)
			except:
				return None
	return 10  # Default to 10 people per page


def main() -> int:
	output_path = Path(__file__).with_name(OUTPUT_FILENAME)
	print("Starting SMC PRS Specialist scraper...")
	print(f"Target: {SEARCH_URL}")
	print("\nUsage:")
	print("  python Test.py [options]")
	print("\nOptions:")
	print("  --headless, -h     Run in headless mode (no browser window)")
	print("  --fast, -f         Run in fast mode (optimized for speed)")
	print("  --ultra-fast, -u  Run in ultra-fast mode (maximum speed)")
	print("  --max-pages=N      Maximum pages to scrape (use 'all' for unlimited)")
	print("  --max-people=N     Maximum people per page (use 'all' for unlimited)")
	print("\nPage Selection (where to start/stop):")
	print("  --start-page=N     Start scraping from page N")
	print("  --start-page=last  Resume from last processed page (auto-detect)")
	print("  --start-page=continue  Same as 'last'")
	print("  --start-page=random Start from a random page (1-100)")
	print("  --end-page=N       Stop scraping at page N")
	print("  --end-page=all     Scrape until the end")
	print("\nSession Management (to prevent errors):")
	print("  --session-refresh=N    Refresh session every N pages (default: 20/15)")
	print("  --browser-restart=N    Restart browser every N pages (default: 30/25)")
	print("  --memory-cleanup=N     Cleanup memory every N pages (default: 10/8)")
	print("  --rate-limit=N         Delay between requests in seconds (default: 1.0/0.8)")
	print("\nBypass Strategies (to avoid detection):")
	print("  --stealth-mode         Enable human-like behavior simulation")
	print("  --fast-stealth         Enable fast stealth mode (speed optimized)")
	print("  --aggressive-refresh   Use more aggressive session refresh (every 10 pages)")
	print("  --conservative-mode    Use maximum stability settings")
	print("\nExamples:")
	print("  # Start from page 100 and scrape 50 pages")
	print("  python Test.py --start-page=100 --end-page=150")
	print("  # Resume from where you left off")
	print("  python Test.py --start-page=last --max-pages=all")
	print("  # Scrape pages 200-300 only")
	print("  python Test.py --start-page=200 --end-page=300")
	print("  # Start from random page")
	print("  python Test.py --start-page=random --max-pages=10")
	print("  # Fast stealth with page range")
	print("  python Test.py --ultra-fast --fast-stealth --start-page=50 --end-page=100")
	print()

	headless_flag = any(arg.lower() in {"--headless", "-h"} for arg in sys.argv[1:])
	fast_flag = any(arg.lower() in {"--fast", "-f"} for arg in sys.argv[1:])
	ultra_fast_flag = any(arg.lower() in {"--ultra-fast", "-u"} for arg in sys.argv[1:])
	stealth_mode = any(arg.lower() in {"--stealth-mode"} for arg in sys.argv[1:])
	fast_stealth_mode = any(arg.lower() in {"--fast-stealth"} for arg in sys.argv[1:])
	aggressive_refresh = any(arg.lower() in {"--aggressive-refresh"} for arg in sys.argv[1:])
	conservative_mode = any(arg.lower() in {"--conservative-mode"} for arg in sys.argv[1:])
	
	# Parse page selection options
	start_page, end_page = _parse_page_range(sys.argv[1:])
	max_pages = _parse_max_pages(sys.argv[1:])
	max_people = _parse_max_people(sys.argv[1:])
	custom_session_config = _parse_session_config(sys.argv[1:])

	# Handle special start page values
	if start_page == -1:  # last/continue
		start_page = _find_last_processed_page()
		if start_page > 1:
			print(f"Auto-detected last processed page: {start_page}")
			print(f"Will resume from page {start_page + 1}")
			start_page += 1  # Start from the next page
		else:
			print("No existing data found, starting from page 1")
			start_page = 1
	
	# Simplified logic: just use max_pages if specified, otherwise scrape all pages
	if max_pages:
		print(f"Will process up to {max_pages} pages")
	else:
		print("Will process ALL available pages")
	
	if max_people:
		print(f"Will process up to {max_people} people per page")
	else:
		print("Will process ALL people on each page")
	
	# Show session management settings
	if custom_session_config:
		print("\nCustom session management settings:")
		for key, value in custom_session_config.items():
			print(f"  {key}: {value}")
	
	# Apply mode-specific configurations
	if conservative_mode:
		# Override with conservative settings
		custom_session_config.update({
			"REFRESH_INTERVAL": 10,
			"BROWSER_RESTART_INTERVAL": 20,
			"MEMORY_CLEANUP_INTERVAL": 5,
			"RATE_LIMIT_DELAY": 1.5
		})
		print("Applied conservative session management settings")
	
	if aggressive_refresh:
		# Override with aggressive settings
		custom_session_config.update({
			"REFRESH_INTERVAL": 10,
			"BROWSER_RESTART_INTERVAL": 20,
			"MEMORY_CLEANUP_INTERVAL": 5
		})
		print("Applied aggressive session management settings")
	
	scraper = SMCPRSSpecialistScraper(headless=headless_flag, fast_mode=fast_flag, ultra_fast=ultra_fast_flag)
	
	# Apply custom session configuration if provided
	if custom_session_config:
		scraper.session_config.update(custom_session_config)
		print(f"Applied custom session configuration")
	
	# Enable stealth mode if requested
	if stealth_mode:
		scraper.stealth_enabled = True
		print("Stealth mode enabled - will simulate human behavior")
		
		if fast_stealth_mode:
			scraper.fast_stealth_mode = True
			print("Fast stealth mode enabled - optimized for speed")
	
	try:
		records = scraper.scrape_all(max_pages=max_pages, max_people=max_people)
		save_records_csv(records, output_path)
		return 0
	except Exception as e:
		print(f"Error during scraping: {e}")
		return 1
	finally:
		scraper.close()


if __name__ == "__main__":
	sys.exit(main())
