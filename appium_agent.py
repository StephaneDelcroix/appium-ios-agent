#!/usr/bin/env python3
"""
Generic Appium Agent for iOS App Automation
Provides primitive UI automation commands - app-specific logic lives outside.

Usage:
    from appium_agent import AppiumAgent
    
    with AppiumAgent(bundle_id="com.example.myapp") as agent:
        agent.tap("MyButton")
        agent.tap_button("Submit")
        text = agent.get_text("ResultLabel")
"""

import json
import time
import subprocess
import sys
from typing import Optional, Dict, Any, List
from appium import webdriver
from appium.options.ios import XCUITestOptions
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException


class AppiumAgent:
    """Generic agent for automating iOS apps via Appium."""
    
    def __init__(
        self,
        bundle_id: str,
        appium_url: str = "http://127.0.0.1:4723",
        udid: Optional[str] = None
    ):
        """
        Initialize the agent.
        
        Args:
            bundle_id: App bundle identifier (e.g., "com.example.myapp")
            appium_url: Appium server URL (default: http://127.0.0.1:4723)
            udid: Simulator UDID (auto-detects booted simulator if None)
        """
        self.bundle_id = bundle_id
        self.appium_url = appium_url
        self.udid = udid or self._get_booted_simulator()
        self.driver: Optional[webdriver.Remote] = None
        self._setup_options()
    
    def _setup_options(self):
        """Configure Appium options."""
        self.options = XCUITestOptions()
        self.options.platform_name = "iOS"
        self.options.device_name = "iPhone"
        self.options.udid = self.udid
        self.options.automation_name = "XCUITest"
        self.options.bundle_id = self.bundle_id
        self.options.no_reset = True
    
    def _get_booted_simulator(self) -> str:
        """Get UDID of first booted iOS simulator."""
        result = subprocess.run(
            ["xcrun", "simctl", "list", "devices", "booted", "-j"],
            capture_output=True, text=True
        )
        data = json.loads(result.stdout)
        for runtime, devices in data.get("devices", {}).items():
            if "iOS" in runtime:
                for device in devices:
                    if device.get("state") == "Booted":
                        return device["udid"]
        raise RuntimeError("No booted iOS simulator found. Boot one with: xcrun simctl boot <device>")
    
    def connect(self) -> "AppiumAgent":
        """Connect to Appium and attach to the app."""
        self.driver = webdriver.Remote(self.appium_url, options=self.options)
        self.driver.implicitly_wait(5)
        return self
    
    def disconnect(self):
        """Disconnect from Appium."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __enter__(self):
        return self.connect()
    
    def __exit__(self, *args):
        self.disconnect()
    
    # ==================== Core Actions ====================
    
    def tap(self, identifier: str, timeout: float = 10) -> bool:
        """
        Tap an element by accessibility ID or name.
        
        Args:
            identifier: Element's accessibility ID or name
            timeout: Max seconds to wait for element
            
        Returns:
            True if tapped successfully, False otherwise
        """
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, identifier))
            )
            element.click()
            return True
        except (NoSuchElementException, TimeoutException):
            try:
                element = self.driver.find_element(AppiumBy.NAME, identifier)
                element.click()
                return True
            except NoSuchElementException:
                return False
    
    def tap_button(self, text: str, timeout: float = 10) -> bool:
        """
        Tap a button by its visible text/label.
        
        Args:
            text: Button's visible text
            timeout: Max seconds to wait
            
        Returns:
            True if tapped successfully, False otherwise
        """
        try:
            xpath = f"//XCUIElementTypeButton[@name='{text}' or @label='{text}']"
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((AppiumBy.XPATH, xpath))
            )
            element.click()
            return True
        except (NoSuchElementException, TimeoutException):
            return self.tap(text, timeout=2)
    
    def type_text(self, identifier: str, text: str, clear: bool = True) -> bool:
        """
        Type text into an input field.
        
        Args:
            identifier: Element's accessibility ID
            text: Text to type
            clear: Clear existing text first (default: True)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            element = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, identifier)
            if clear:
                element.clear()
            element.send_keys(text)
            return True
        except NoSuchElementException:
            return False
    
    def get_text(self, identifier: str) -> Optional[str]:
        """
        Get text content of an element.
        
        Args:
            identifier: Element's accessibility ID
            
        Returns:
            Element's text, or None if not found
        """
        try:
            element = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, identifier)
            return element.text or element.get_attribute("value") or element.get_attribute("label")
        except NoSuchElementException:
            return None
    
    def exists(self, identifier: str) -> bool:
        """Check if an element exists by accessibility ID."""
        try:
            self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, identifier)
            return True
        except NoSuchElementException:
            return False
    
    def wait(self, seconds: float = 1):
        """Wait for a duration (seconds)."""
        time.sleep(seconds)
    
    def wait_for(self, identifier: str, timeout: float = 10) -> bool:
        """
        Wait for an element to appear.
        
        Args:
            identifier: Element's accessibility ID
            timeout: Max seconds to wait
            
        Returns:
            True if element appeared, False if timeout
        """
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, identifier))
            )
            return True
        except TimeoutException:
            return False
    
    # ==================== Gestures ====================
    
    def swipe(self, direction: str = "up", duration: int = 500):
        """
        Swipe in a direction.
        
        Args:
            direction: 'up', 'down', 'left', or 'right'
            duration: Swipe duration in milliseconds
        """
        size = self.driver.get_window_size()
        w, h = size['width'], size['height']
        coords = {
            'up': (w//2, h*0.7, w//2, h*0.3),
            'down': (w//2, h*0.3, w//2, h*0.7),
            'left': (w*0.8, h//2, w*0.2, h//2),
            'right': (w*0.2, h//2, w*0.8, h//2),
        }
        start_x, start_y, end_x, end_y = coords.get(direction, coords['up'])
        self.driver.swipe(int(start_x), int(start_y), int(end_x), int(end_y), duration)
    
    def tap_coords(self, x: int, y: int):
        """Tap at specific screen coordinates."""
        from appium.webdriver.common.touch_action import TouchAction
        action = TouchAction(self.driver)
        action.tap(x=x, y=y).perform()
    
    # ==================== Debug & Inspection ====================
    
    def screenshot(self, path: Optional[str] = None) -> str:
        """
        Take a screenshot.
        
        Args:
            path: File path to save (optional)
            
        Returns:
            File path if saved, or base64 string if no path given
        """
        if path:
            self.driver.save_screenshot(path)
            return path
        return self.driver.get_screenshot_as_base64()
    
    def page_source(self) -> str:
        """Get XML source of current page (for debugging)."""
        return self.driver.page_source
    
    def list_buttons(self) -> List[str]:
        """List all visible button labels."""
        elements = self.driver.find_elements(AppiumBy.CLASS_NAME, "XCUIElementTypeButton")
        buttons = []
        for e in elements:
            label = e.get_attribute("label") or e.get_attribute("name") or e.text
            if label:
                buttons.append(label)
        return buttons
    
    def list_elements(self) -> List[Dict[str, Any]]:
        """List all elements with their identifiers (limited to 100)."""
        elements = self.driver.find_elements(AppiumBy.XPATH, "//*")
        result = []
        for e in elements[:100]:
            try:
                result.append({
                    "type": e.tag_name,
                    "name": e.get_attribute("name"),
                    "label": e.get_attribute("label"),
                    "value": e.get_attribute("value"),
                    "enabled": e.is_enabled(),
                })
            except:
                pass
        return result


def is_appium_running(url: str = "http://127.0.0.1:4723") -> bool:
    """Check if Appium server is running."""
    import socket
    from urllib.parse import urlparse
    parsed = urlparse(url)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or 4723
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex((host, port))
    sock.close()
    return result == 0


# ==================== CLI Interface ====================

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Generic iOS App Automation Agent",
        epilog="Example: python appium_agent.py --bundle-id com.example.app --tap MyButton --get-text ResultLabel"
    )
    parser.add_argument("--bundle-id", type=str, required=True, help="App bundle identifier")
    parser.add_argument("--tap", type=str, help="Tap element by identifier")
    parser.add_argument("--tap-button", type=str, help="Tap button by text")
    parser.add_argument("--type", nargs=2, metavar=("ID", "TEXT"), help="Type text into field")
    parser.add_argument("--get-text", type=str, help="Get text from element")
    parser.add_argument("--wait", type=float, default=0, help="Wait seconds after action")
    parser.add_argument("--screenshot", type=str, help="Save screenshot to path")
    parser.add_argument("--list-buttons", action="store_true", help="List all buttons")
    parser.add_argument("--page-source", action="store_true", help="Print page source XML")
    parser.add_argument("--appium-url", type=str, default="http://127.0.0.1:4723", help="Appium server URL")
    
    args = parser.parse_args()
    
    if not is_appium_running(args.appium_url):
        print("Error: Appium server not running. Start with: appium --relaxed-security")
        sys.exit(1)
    
    with AppiumAgent(bundle_id=args.bundle_id, appium_url=args.appium_url) as agent:
        if args.tap:
            success = agent.tap(args.tap)
            print(f"tap '{args.tap}': {'ok' if success else 'not found'}")
        
        if args.tap_button:
            success = agent.tap_button(args.tap_button)
            print(f"tap_button '{args.tap_button}': {'ok' if success else 'not found'}")
        
        if args.type:
            identifier, text = args.type
            success = agent.type_text(identifier, text)
            print(f"type '{identifier}': {'ok' if success else 'not found'}")
        
        if args.wait:
            agent.wait(args.wait)
        
        if args.get_text:
            text = agent.get_text(args.get_text)
            print(f"text '{args.get_text}': {text}")
        
        if args.screenshot:
            agent.screenshot(args.screenshot)
            print(f"screenshot: {args.screenshot}")
        
        if args.list_buttons:
            print("buttons:")
            for btn in agent.list_buttons():
                print(f"  - {btn}")
        
        if args.page_source:
            print(agent.page_source())


if __name__ == "__main__":
    main()
