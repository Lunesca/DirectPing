Prerequisites & Downloads


Before launching the interface,
ensure your environments meet the core framework requirements:



>Python 3.x (64-bit) * If you don't have it, download and run the installer from the official page: python.org/downloads


 Important: Check the box that says "Add Python to PATH" during installation.



>Windows Curses Support Sublayer

The standard Python curses module is designed for Unix/Linux systems.
 To make it work seamlessly on Windows Command Prompt, install the windows-curses drop-in replacement layout wheel.


Installation & Setup


>Clone or Download the Project Workspace
Save your script file as directping.py inside a dedicated directory (e.g., C:\Users\YourName\Desktop\DirectPing\).



>Install the Curses Extension

 Open a standard Command Prompt (cmd), navigate to your project directory, and execute the following installation package:



 pip install windows-curses


Operational Instructions


To establish a link, both machines must be connected to the SAME Wi-Fi network or mobile Hotspot.



Step 1: The Host Starts the Server
Open Command Prompt, run the script:

 


py directping.py


>Use the LEFT/RIGHT ARROW KEYS to highlight the [ HOST ] button and press ENTER.

 The configuration layout status box will pop open. Look at the status line, it will read:
> Port: 5555, Type [192.168.XX.XX:5555] on Receiver's end.



 Share that generated key string directly with your peer.
 The terminal engine will now safely stand by for an incoming connection.



Step 2: The Receiver Joins the Session


>Open Command Prompt on the second computer and run the same script: 
py main.py

 Use the ARROW KEYS to highlight the [ JOIN ] button and press ENTER.


 The configuration panel will request your link configuration.


 Type or paste the exact key provided by the Host (e.g., 192.168.29.105:5555) into the input field and press ENTER.


Network Layout Diagnostics


>Connection Failures:
 If you encounter a HANDSHAKE FAILURE error, verify that both computers are definitely joined to the same Hotspot and that your Windows Firewall isn't entirely blocking Python's port communications locally.



>Workspace Resolution:
 Ensure your Command Prompt console window layout metrics are stretched to at least 80x25 characters to prevent the structural borders from compressing.