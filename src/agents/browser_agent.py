"""
GENESIS Browser Agent
Web automation using Playwright with stealth features
"""

import asyncio
import time
from typing import Optional, Dict, Any, List
from pathlib import Path
from loguru import logger

try:
    from playwright.async_api import async_playwright, Page, Browser
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("playwright not available - run: pip install playwright && playwright install")


class BrowserAgent:
    """
    Browser automation agent using Playwright
    Handles web navigation, form filling, and interactions
    """
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.context = None
        
        if not PLAYWRIGHT_AVAILABLE:
            logger.error("Playwright not installed!")
            
    async def start(self):
        """Start the browser"""
        if not PLAYWRIGHT_AVAILABLE:
            return False
            
        try:
            self.playwright = await async_playwright().start()
            
            # Launch with stealth settings
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                ]
            )
            
            # Create context with realistic settings
            self.context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York',
            )
            
            # Add stealth scripts
            await self.context.add_init_script("""
                // Remove webdriver flag
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                
                // Mock plugins
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });
                
                // Mock languages
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });
            """)
            
            self.page = await self.context.new_page()
            
            logger.info("🌐 Browser started successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            return False
            
    async def stop(self):
        """Stop the browser"""
        try:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("🌐 Browser stopped")
        except Exception as e:
            logger.error(f"Error stopping browser: {e}")
            
    async def navigate(self, url: str, wait_until: str = "domcontentloaded") -> bool:
        """
        Navigate to a URL
        
        Args:
            url: URL to navigate to
            wait_until: When to consider navigation done
            
        Returns:
            True if successful
        """
        if not self.page:
            await self.start()
            
        try:
            logger.info(f"🌐 Navigating to: {url}")
            await self.page.goto(url, wait_until=wait_until, timeout=30000)
            await self._random_delay()
            return True
            
        except Exception as e:
            logger.error(f"Navigation failed: {e}")
            return False
            
    async def click(self, selector: str = None, text: str = None) -> bool:
        """
        Click an element
        
        Args:
            selector: CSS selector
            text: Text content to find and click
            
        Returns:
            True if successful
        """
        if not self.page:
            return False
            
        try:
            if text:
                # Find by text content
                element = self.page.get_by_text(text, exact=False).first
                await element.click()
            elif selector:
                await self.page.click(selector)
            else:
                return False
                
            await self._random_delay()
            logger.debug(f"Clicked: {selector or text}")
            return True
            
        except Exception as e:
            logger.error(f"Click failed: {e}")
            return False
            
    async def type_text(self, selector: str = None, text: str = "", delay: int = 50) -> bool:
        """
        Type text into an element
        
        Args:
            selector: CSS selector (or None to type in focused element)
            text: Text to type
            delay: Delay between keystrokes in ms
            
        Returns:
            True if successful
        """
        if not self.page:
            return False
            
        try:
            if selector:
                await self.page.fill(selector, "")  # Clear first
                await self.page.type(selector, text, delay=delay)
            else:
                await self.page.keyboard.type(text, delay=delay)
                
            await self._random_delay()
            logger.debug(f"Typed: {text[:30]}...")
            return True
            
        except Exception as e:
            logger.error(f"Type failed: {e}")
            return False
            
    async def press_key(self, key: str) -> bool:
        """Press a keyboard key"""
        if not self.page:
            return False
            
        try:
            await self.page.keyboard.press(key)
            await self._random_delay()
            return True
        except Exception as e:
            logger.error(f"Key press failed: {e}")
            return False
            
    async def scroll(self, direction: str = "down", amount: int = 500) -> bool:
        """Scroll the page"""
        if not self.page:
            return False
            
        try:
            delta = amount if direction == "down" else -amount
            await self.page.mouse.wheel(0, delta)
            await self._random_delay()
            return True
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return False
            
    async def screenshot(self, path: str = None) -> Optional[bytes]:
        """Take a screenshot"""
        if not self.page:
            return None
            
        try:
            if path:
                await self.page.screenshot(path=path)
                logger.debug(f"Screenshot saved: {path}")
                return None
            else:
                return await self.page.screenshot()
        except Exception as e:
            logger.error(f"Screenshot failed: {e}")
            return None
            
    async def get_text(self) -> str:
        """Get all text content from the page"""
        if not self.page:
            return ""
            
        try:
            return await self.page.inner_text("body")
        except:
            return ""
            
    async def get_title(self) -> str:
        """Get page title"""
        if not self.page:
            return ""
            
        try:
            return await self.page.title()
        except:
            return ""
            
    async def wait_for(self, selector: str = None, text: str = None, timeout: int = 10000) -> bool:
        """Wait for element to appear"""
        if not self.page:
            return False
            
        try:
            if text:
                await self.page.get_by_text(text).wait_for(timeout=timeout)
            elif selector:
                await self.page.wait_for_selector(selector, timeout=timeout)
            return True
        except:
            return False
            
    async def fill_form(self, form_data: Dict[str, str]) -> bool:
        """
        Fill a form with data
        
        Args:
            form_data: Dict of {selector: value} or {label: value}
            
        Returns:
            True if all fields filled
        """
        if not self.page:
            return False
            
        success = True
        for field, value in form_data.items():
            try:
                # Try as selector first
                try:
                    await self.page.fill(field, value)
                except:
                    # Try as label
                    element = self.page.get_by_label(field)
                    await element.fill(value)
                    
                await self._random_delay(0.1, 0.3)
                
            except Exception as e:
                logger.warning(f"Could not fill '{field}': {e}")
                success = False
                
        return success
        
    async def search_google(self, query: str) -> bool:
        """Perform a Google search"""
        await self.navigate("https://www.google.com")
        await self._random_delay()
        
        # Accept cookies if prompted
        try:
            await self.page.click("text=Accept all", timeout=3000)
        except:
            pass
            
        # Type search query
        await self.type_text('textarea[name="q"]', query)
        await self.press_key("Enter")
        await self.page.wait_for_load_state("domcontentloaded")
        
        logger.info(f"🔍 Searched Google for: {query}")
        return True
        
    async def extract_links(self) -> List[Dict[str, str]]:
        """Extract all links from the page"""
        if not self.page:
            return []
            
        try:
            links = await self.page.eval_on_selector_all(
                "a[href]",
                """elements => elements.map(el => ({
                    text: el.innerText.trim(),
                    href: el.href
                }))"""
            )
            return links
        except:
            return []
            
    async def _random_delay(self, min_sec: float = 0.5, max_sec: float = 1.5):
        """Add human-like random delay"""
        import random
        delay = random.uniform(min_sec, max_sec)
        await asyncio.sleep(delay)


class BrowserAgentSync:
    """Synchronous wrapper for BrowserAgent"""
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self._agent = None
        
    def _get_agent(self):
        if self._agent is None:
            self._agent = BrowserAgent(self.headless)
        return self._agent
        
    def navigate(self, url: str) -> bool:
        return asyncio.run(self._get_agent().navigate(url))
        
    def click(self, selector: str = None, text: str = None) -> bool:
        return asyncio.run(self._get_agent().click(selector, text))
        
    def type_text(self, selector: str, text: str) -> bool:
        return asyncio.run(self._get_agent().type_text(selector, text))
        
    def search_google(self, query: str) -> bool:
        return asyncio.run(self._get_agent().search_google(query))
        
    def stop(self):
        if self._agent:
            asyncio.run(self._agent.stop())
