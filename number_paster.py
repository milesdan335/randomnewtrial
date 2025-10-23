import keyboard
import pyperclip
import time
import threading
import sys

class ItemPaster:
    def __init__(self):
        self.numbers = []  # Still using 'numbers' for backward compatibility
        self.current_index = 0
        self.lock = threading.Lock()
        self.delimiter = None
        
    def select_delimiter(self):
        """Prompt user to select the delimiter to use for the entire session"""
        print("\nEnter delimiter to separate items:")
        print("Type 'space' for space delimiter")
        print("Type ',' for comma delimiter")
        print("Type ', ' for comma+space delimiter")
        print("Type '/N' for newline delimiter")
        self.delimiter = input("> ")
        print(f"Delimiter set: '{self.delimiter}'")
        
    def register_numbers(self):
        """Register the currently copied text for sequential pasting"""
        try:
            # Get the current clipboard content
            clipboard_text = pyperclip.paste()
            
            # Process based on delimiter choice
            if self.delimiter.lower() == 'space':
                items = clipboard_text.strip().split()
            elif self.delimiter == ',':
                items = [item.strip() for item in clipboard_text.strip().split(',')]
            elif self.delimiter == ', ':
                items = [item.strip() for item in clipboard_text.strip().split(', ')]
            elif self.delimiter.upper() == '/N':
                items = [item.strip() for item in clipboard_text.strip().split('\n')]
            else:
                items = [item.strip() for item in clipboard_text.strip().split(self.delimiter)]
            
            # Filter out empty entries
            valid_items = [item for item in items if item]
            
            if valid_items:
                with self.lock:
                    self.numbers = valid_items
                    self.current_index = 0
                print(f"Registered {len(valid_items)} items: {valid_items}")
            else:
                print("No valid items found in clipboard")
                
        except Exception as e:
            print(f"Error registering items: {e}")
    
    def paste_next_item(self):
        """Paste the next item in sequence"""
        with self.lock:
            if self.current_index < len(self.numbers):
                item = self.numbers[self.current_index]
                self.current_index += 1
                
                try:
                    # Store current clipboard content
                    original_clipboard = pyperclip.paste()
                    
                    # Set clipboard to the item
                    pyperclip.copy(item)
                    
                    # Longer delay to ensure clipboard is set
                    time.sleep(0.1)
                    
                    # Use write instead of send for more reliable pasting
                    keyboard.write(item)
                    
                    # Restore original clipboard content
                    time.sleep(0.1)
                    pyperclip.copy(original_clipboard)
                    
                    print(f"Pasted item {self.current_index}/{len(self.numbers)}: {item}")
                    
                    if self.current_index >= len(self.numbers):
                        print("All items have been pasted. Copy new items with Alt+C to continue.")
                except Exception as e:
                    print(f"Error pasting item: {e}")
            else:
                print("No more items to paste. Copy new items with Alt+C to continue.")
    
    def run(self):
        """Start the hotkey listener"""
        print("Item Paster started!")
        
        # Get delimiter at startup
        self.select_delimiter()
        
        print("Press Alt+C to register copied items (using the selected delimiter)")
        print("Press Alt+V to paste items sequentially")
        print("Press Ctrl+Q to quit")
        print(f"\nCurrent delimiter: '{self.delimiter}'")
        print("\nIMPORTANT: Make sure this window is NOT focused when using Alt+V")
        print("The script must run in the background while you work in other applications")
        
        # Register hotkeys globally
        keyboard.add_hotkey('alt+c', self.register_numbers, suppress=True)
        keyboard.add_hotkey('alt+v', self.paste_next_item, suppress=True)
        keyboard.add_hotkey('ctrl+q', lambda: self.quit_app(), suppress=True)
        
        # Keep the script running
        try:
            keyboard.wait('ctrl+q')
        except KeyboardInterrupt:
            pass
        finally:
            self.quit_app()
    
    def quit_app(self):
        """Cleanly quit the application"""
        print("\nItem Paster stopped.")
        # First unhook specific hotkeys
        try:
            keyboard.remove_hotkey('alt+c')
        except:
            pass
            
        try:
            keyboard.remove_hotkey('alt+v')
        except:
            pass
            
        try:
            keyboard.remove_hotkey('ctrl+q')
        except:
            pass
        
        # Then unhook everything else to be thorough
        keyboard.unhook_all()
        
        # Small delay to ensure all hooks are released
        time.sleep(0.1)
        
        sys.exit(0)

if __name__ == "__main__":
    paster = ItemPaster()
    paster.run()
