
Control Subway Surfers with Hand Gestures
This project is a Python script designed to control the game Subway Surfers on a PC using hand gestures via a webcam. The script recognizes the number of raised fingers for each hand and translates them into the basic in-game actions (right, left, jump, slide).

Features
🎮 Two-Handed Control: Use your right hand to control right and up movements, and your left hand for left and down movements.
🖼️ Background Removal: The script automatically removes the real background and replaces it with an image of your choice (background.png).
📝 Visual Instructions: The camera window displays clear instructions for the available gestures.
👁️ Show/Hide Hand Landmarks: You can press the v key to show or hide the lines and dots on your hands for better visibility.

Requirements
To run this project, you will need to have Python installed, along with the following libraries:

🐍 Python 3.7+
📸 OpenCV (opencv-python)
🖐️ MediaPipe (medipe)
🔢 NumPy (numpy)
🤖 PyAutoGUI (pyautogui)

Installation
Make sure you have Python installed on your system.

Install all the required libraries at once using pip with the following command in your terminal (Command Prompt or Terminal):

pip install opencv-python mediapipe numpy pyautogui

How to Use
Background Image: Place an image named background.png in the same folder as the script. This image will be your default background.

Run as Administrator (Very Important):
❗ To allow the script to control the game on an emulator, it must be run with administrator privileges.
❗ If you are using a code editor like Visual Studio Code, run the editor itself as an administrator and then open the script through it.

Emulator Compatibility:
✅ This script is specifically designed to work with Subway Surfers running on emulators like GameLoop.
⚠️ The script may not work correctly if the game has an advanced anti-cheat system that blocks external inputs.

Running the Script:
▶️ Run the script.
⏱️ You will have a 5-second delay to switch to the game window.
👇 After the delay, start using the following gestures to control the game:
➡️ Right Hand (2 or 3 fingers): Move Right.
⬆️ Right Hand (5 fingers): Move Up (Jump).
⬅️ Left Hand (2 or 3 fingers): Move Left.
⬇️ Left Hand (5 fingers): Move Down (Slide).
👁️ Press the v key in the camera window to show/hide hand landmarks.
⏹️ Press the ESC key to close the program.

License
This project is licensed under the MIT License. See the LICENSE file for more details.