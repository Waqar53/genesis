"""
GENESIS Vision System
Screen understanding using OCR and local Vision AI (Moondream)
100% FREE - runs locally!
"""

import io
import base64
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from loguru import logger

try:
    from PIL import Image, ImageGrab
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("PIL not available")

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV not available")

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False
    logger.warning("EasyOCR not available")


class VisionSystem:
    """
    Computer vision system for understanding what's on screen
    Uses FREE local models!
    """
    
    def __init__(self, config=None):
        from src.core.config import config as default_config
        self.config = config or default_config.vision
        
        # OCR engine
        self.ocr_reader = None
        if EASYOCR_AVAILABLE:
            logger.info("Loading EasyOCR...")
            self.ocr_reader = easyocr.Reader(['en'], gpu=self._has_gpu())
            logger.info("✅ EasyOCR loaded")
            
        # Vision model (Moondream) - loaded on demand
        self.vision_model = None
        self.vision_processor = None
        
        logger.info("👁️ Vision system initialized")
        
    def _has_gpu(self) -> bool:
        """Check if GPU is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False
            
    def _load_vision_model(self):
        """Load Moondream vision model (lazy loading)"""
        if self.vision_model is not None:
            return True
            
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch
            
            model_id = self.config.model
            logger.info(f"Loading vision model: {model_id}...")
            
            # Determine device
            if torch.cuda.is_available():
                device = "cuda"
                dtype = torch.float16
            else:
                device = "cpu"
                dtype = torch.float32
                
            self.vision_model = AutoModelForCausalLM.from_pretrained(
                model_id,
                trust_remote_code=True,
                torch_dtype=dtype
            ).to(device)
            
            self.vision_tokenizer = AutoTokenizer.from_pretrained(
                model_id,
                trust_remote_code=True
            )
            
            logger.info(f"✅ Vision model loaded on {device}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load vision model: {e}")
            return False
            
    def capture_screen(self, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Image.Image]:
        """
        Capture screenshot
        
        Args:
            region: (left, top, right, bottom) or None for full screen
            
        Returns:
            PIL Image or None
        """
        if not PIL_AVAILABLE:
            logger.error("PIL not available for screen capture")
            return None
            
        try:
            if region:
                screenshot = ImageGrab.grab(bbox=region)
            else:
                screenshot = ImageGrab.grab()
                
            logger.debug(f"📸 Screenshot captured: {screenshot.size}")
            return screenshot
            
        except Exception as e:
            logger.error(f"Screenshot failed: {e}")
            return None
            
    def extract_text(self, image: Optional[Image.Image] = None) -> str:
        """
        Extract all text from screen using OCR
        
        Args:
            image: PIL Image or None (captures screen)
            
        Returns:
            Extracted text
        """
        if image is None:
            image = self.capture_screen()
            
        if image is None or not EASYOCR_AVAILABLE:
            return ""
            
        try:
            # Convert to numpy array
            image_np = np.array(image)
            
            # Run OCR
            results = self.ocr_reader.readtext(image_np)
            
            # Extract text
            text = " ".join([result[1] for result in results])
            logger.debug(f"📝 OCR extracted {len(text)} characters")
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""
            
    def get_text_boxes(self, image: Optional[Image.Image] = None) -> List[Dict[str, Any]]:
        """
        Get bounding boxes for all text elements
        
        Args:
            image: PIL Image or None
            
        Returns:
            List of {text, bbox, confidence}
        """
        if image is None:
            image = self.capture_screen()
            
        if image is None or not EASYOCR_AVAILABLE:
            return []
            
        try:
            image_np = np.array(image)
            results = self.ocr_reader.readtext(image_np)
            
            boxes = []
            for bbox, text, confidence in results:
                # Convert bbox to (x, y, w, h)
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                
                x = int(min(x_coords))
                y = int(min(y_coords))
                w = int(max(x_coords) - x)
                h = int(max(y_coords) - y)
                
                boxes.append({
                    "text": text,
                    "bbox": (x, y, w, h),
                    "center": (x + w // 2, y + h // 2),
                    "confidence": confidence
                })
                
            return boxes
            
        except Exception as e:
            logger.error(f"Text box extraction failed: {e}")
            return []
            
    def describe_screen(
        self, 
        image: Optional[Image.Image] = None,
        query: str = "Describe what you see on this computer screen."
    ) -> str:
        """
        Use local vision AI to understand what's on screen
        
        Args:
            image: PIL Image or None
            query: Question about the image
            
        Returns:
            Natural language description
        """
        if image is None:
            image = self.capture_screen()
            
        if image is None:
            return "Could not capture screen"
            
        # Try to use Moondream
        if self._load_vision_model():
            try:
                enc_image = self.vision_model.encode_image(image)
                answer = self.vision_model.answer_question(enc_image, query, self.vision_tokenizer)
                logger.debug(f"👁️ Vision AI: {answer[:100]}...")
                return answer
                
            except Exception as e:
                logger.error(f"Vision AI failed: {e}")
                
        # Fallback: use OCR
        text = self.extract_text(image)
        if text:
            return f"Screen text content: {text}"
        return "Could not analyze screen"
        
    def find_element_by_text(
        self,
        target_text: str,
        image: Optional[Image.Image] = None,
        partial_match: bool = True
    ) -> Optional[Tuple[int, int]]:
        """
        Find element on screen by text
        
        Args:
            target_text: Text to search for
            image: PIL Image or None
            partial_match: Allow partial text matches
            
        Returns:
            (x, y) center coordinates or None
        """
        boxes = self.get_text_boxes(image)
        target_lower = target_text.lower()
        
        for box in boxes:
            box_text = box["text"].lower()
            
            if partial_match:
                if target_lower in box_text or box_text in target_lower:
                    logger.info(f"Found '{target_text}' at {box['center']}")
                    return box["center"]
            else:
                if box_text == target_lower:
                    logger.info(f"Found '{target_text}' at {box['center']}")
                    return box["center"]
                    
        logger.warning(f"Could not find text: '{target_text}'")
        return None
        
    def find_element_by_description(
        self,
        description: str,
        image: Optional[Image.Image] = None
    ) -> Optional[Tuple[int, int]]:
        """
        Find element by natural language description using Vision AI
        
        Args:
            description: What to look for (e.g., "blue Submit button")
            image: PIL Image or None
            
        Returns:
            (x, y) center coordinates or None
        """
        if image is None:
            image = self.capture_screen()
            
        if image is None:
            return None
            
        # First try OCR-based search
        coords = self.find_element_by_text(description, image)
        if coords:
            return coords
            
        # Use Vision AI for complex descriptions
        if self._load_vision_model():
            try:
                query = f"Find the {description} on this screen. Return its approximate location as 'x: [number], y: [number]' in pixels from the top-left corner."
                
                enc_image = self.vision_model.encode_image(image)
                response = self.vision_model.answer_question(enc_image, query, self.vision_tokenizer)
                
                # Try to parse coordinates from response
                import re
                match = re.search(r'x:\s*(\d+).*?y:\s*(\d+)', response, re.IGNORECASE)
                if match:
                    x, y = int(match.group(1)), int(match.group(2))
                    logger.info(f"Vision AI found '{description}' at ({x}, {y})")
                    return (x, y)
                    
            except Exception as e:
                logger.error(f"Vision AI element search failed: {e}")
                
        return None
        
    def get_active_window_title(self) -> str:
        """Get the title of the active window"""
        import platform
        
        try:
            system = platform.system()
            
            if system == "Darwin":  # macOS
                from AppKit import NSWorkspace
                active_app = NSWorkspace.sharedWorkspace().frontmostApplication()
                return active_app.localizedName()
                
            elif system == "Windows":
                import win32gui
                window = win32gui.GetForegroundWindow()
                return win32gui.GetWindowText(window)
                
            elif system == "Linux":
                import subprocess
                result = subprocess.run(
                    ['xdotool', 'getactivewindow', 'getwindowname'],
                    capture_output=True, text=True
                )
                return result.stdout.strip()
                
        except Exception as e:
            logger.warning(f"Could not get active window: {e}")
            
        return "Unknown"
        
    def get_context(self) -> Dict[str, Any]:
        """
        Get comprehensive understanding of current screen
        
        Returns:
            Context dictionary
        """
        screenshot = self.capture_screen()
        
        context = {
            "active_window": self.get_active_window_title(),
            "screen_size": screenshot.size if screenshot else (0, 0),
            "text_content": self.extract_text(screenshot) if screenshot else "",
            "text_elements": self.get_text_boxes(screenshot) if screenshot else [],
        }
        
        return context
