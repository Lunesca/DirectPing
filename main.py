import socket
import threading
import curses
import sys

# Thread safety lock for screen drawing operations
screen_lock = threading.Lock()
messages = []

# Compact 90s ASCII Art Logo (71 columns wide)
LOGO = [
    " ▄▄▄▄     ▀                        ▄   ▄▄▄▄▄    ▀               ",
    " █   ▀▄ ▄▄▄   ▄ ▄▄   ▄▄▄    ▄▄▄  ▄▄█▄▄ █   ▀█ ▄▄▄   ▄ ▄▄   ▄▄▄▄ ",
    " █    █   █   █▀  ▀ █▀  █  █▀  ▀   █   █▄▄▄█▀   █   █▀  █ █▀ ▀█ ",
    " █    █   █   █     █▀▀▀▀  █       █   █        █   █   █ █   █ ",
    " █▄▄▄▀  ▄▄█▄▄ █     ▀█▄▄▀  ▀█▄▄▀   ▀▄▄ █      ▄▄█▄▄ █   █ ▀█▄▀█ ",
    "                                                           ▄  █ ",
    "                                                            ▀▀  ",
]

def get_local_ip():
    """Automatically detects the computer's current IP address on the Hotspot/Wi-Fi network."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

def receive_messages(sock, chat_win):
    """Monitors the socket stream and pushes new text into the upper pane."""
    global messages
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                append_message(chat_win, "[!] Peer disconnected.")
                break
            
            message = data.decode('utf-8')
            append_message(chat_win, f"[Peer]: {message}")
            
        except Exception:
            append_message(chat_win, "[!] Connection lost.")
            break
    sys.exit()

def append_message(win, text):
    """Clears the inner chat window pane and reprints scrolled message history with raw clipping."""
    global messages
    with screen_lock:
        messages.append(text)
        win.erase()
        
        max_y, max_x = win.getmaxyx()
        visible_messages = messages[-max_y:]
        
        for idx, msg in enumerate(visible_messages):
            try:
                win.addstr(idx, 0, msg[:max_x])
            except curses.error:
                pass
        win.refresh()

def draw_input_prompt(win):
    """Resets the typing cursor area inside the lower layout pane with clean left alignment."""
    with screen_lock:
        win.erase()
        win.addstr(0, 1, "> ")
        win.refresh()

def draw_landing_page(stdscr, total_y, total_x, current_selection, action_panel=None, host_ip_key="", status_text=""):
    """Draws the master layout containing the logo, buttons, and context-aware action boxes."""
    stdscr.erase()
    stdscr.box()
    
    # 1. DRAW THE LOGO AT THE TOP
    logo_width = len(LOGO[0])
    logo_height = len(LOGO)
    start_y = 2  
    start_x = (total_x - logo_width) // 2
    
    for i, line in enumerate(LOGO):
        try:
            stdscr.addstr(start_y + i, start_x, line, curses.A_BOLD)
        except curses.error:
            pass
            
    # 2. HORIZONTAL DIVIDING LINE
    underline_y = start_y + logo_height + 1
    try:
        stdscr.hline(underline_y, 2, curses.ACS_HLINE, total_x - 4)
    except curses.error:
        pass
    
    # 3. DRAW STRUCTURAL NAVIGATIONAL BUTTONS
    buttons_total_width = 39
    btn_start_x = (total_x - buttons_total_width) // 2
    menu_y = underline_y + 2
    
    b1_top, b1_mid, b1_bot = "┌────────┐", "│  HOST  │", "└────────┘"
    b2_top, b2_mid, b2_bot = "┌────────┐", "│  JOIN  │", "└────────┘"
    b3_top, b3_mid, b3_bot = "┌─────────┐", "│  LEAVE  │", "└─────────┘"
    
    x_host = btn_start_x
    x_join = btn_start_x + 14
    x_leave = btn_start_x + 28
    
    attr_host  = curses.A_REVERSE if current_selection == 0 else curses.A_NORMAL
    attr_join  = curses.A_REVERSE if current_selection == 1 else curses.A_NORMAL
    attr_leave = curses.A_REVERSE if current_selection == 2 else curses.A_NORMAL
    
    try:
        stdscr.addstr(menu_y,     x_host, b1_top,  attr_host)
        stdscr.addstr(menu_y + 1, x_host, b1_mid,  attr_host)
        stdscr.addstr(menu_y + 2, x_host, b1_bot,  attr_host)
        
        stdscr.addstr(menu_y,     x_join, b2_top,  attr_join)
        stdscr.addstr(menu_y + 1, x_join, b2_mid,  attr_join)
        stdscr.addstr(menu_y + 2, x_join, b2_bot,  attr_join)
        
        stdscr.addstr(menu_y,     x_leave, b3_top, attr_leave)
        stdscr.addstr(menu_y + 1, x_leave, b3_mid, attr_leave)
        stdscr.addstr(menu_y + 2, x_leave, b3_bot, attr_leave)
    except curses.error:
        pass
    
    # 4. CONDITIONAL ACTION RECTANGLE COMPONENT
    if action_panel:
        panel_height = 7
        panel_width = 74
        panel_y = menu_y + 4
        panel_x = (total_x - panel_width) // 2
        
        try:
            for h in range(panel_height):
                if h == 0:
                    stdscr.addstr(panel_y + h, panel_x, "┌" + "─"*(panel_width-2) + "┐")
                elif h == panel_height - 1:
                    stdscr.addstr(panel_y + h, panel_x, "└" + "─"*(panel_width-2) + "┘")
                else:
                    stdscr.addstr(panel_y + h, panel_x, "│" + " "*(panel_width-2) + "│")
            
            if action_panel == 'HOST':
                stdscr.addstr(panel_y + 1, panel_x + 3, "> Hosting a new DirectPing via local Hotspot network.", curses.A_BOLD)
                stdscr.addstr(panel_y + 2, panel_x + 3, f"> Port: 5555, Type [{host_ip_key}] on Receiver's end.", curses.A_NORMAL)
                stdscr.addstr(panel_y + 3, panel_x + 3, "> Your DirectPing is completely Private and Secure.", curses.A_DIM)
                stdscr.addstr(panel_y + 5, panel_x + 3, f"[STATUS]: {status_text}", curses.A_REVERSE)
                
            elif action_panel == 'JOIN':
                stdscr.addstr(panel_y + 1, panel_x + 3, "> Joining a new DirectPing via local Hotspot network.", curses.A_BOLD)
                stdscr.addstr(panel_y + 2, panel_x + 3, "> Your DirectPing is completely Private and Secure.", curses.A_DIM)
                stdscr.addstr(panel_y + 4, panel_x + 3, "> Enter the Key: ", curses.A_NORMAL)
                if status_text:
                    stdscr.addstr(panel_y + 5, panel_x + 3, f"[STATUS]: {status_text}", curses.A_REVERSE)
        except curses.error:
            pass

    # 5. BOTTOM FOOTER STATUS BAR (Updated Branding)
    footer_text = " Made in House for LAN Communications!  Python x64bit "
    try:
        stdscr.addstr(total_y - 1, (total_x - len(footer_text)) // 2, footer_text, curses.A_REVERSE)
    except curses.error:
        pass
        
    stdscr.refresh()

def directping_ui(stdscr):
    curses.curs_set(0)  
    total_y, total_x = stdscr.getmaxyx()
    
    if total_y < 25 or total_x < 80:
        curses.endwin()
        print("\n" + "="*70)
        print("[!] ERROR: Terminal window dimension profile is too compressed.")
        print(f"    Current Workspace Size: {total_x}x{total_y}")
        print("    Required Workspace Size: 80x25 or larger to render configuration cells.")
        print("\n[✔] FIX: Expand your terminal layout buffer slightly and run again!")
        print("="*70 + "\n")
        return

    current_selection = 0  
    peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    role = ''
    
    # --- UI MENU SELECTION LOOP ---
    while True:
        draw_landing_page(stdscr, total_y, total_x, current_selection)
        ch = stdscr.getch()
        
        if ch == curses.KEY_LEFT:
            current_selection = (current_selection - 1) % 3
        elif ch == curses.KEY_RIGHT:
            current_selection = (current_selection + 1) % 3
        elif ch in (10, 13, curses.KEY_ENTER):  
            if current_selection == 2:
                return  
            role = 'H' if current_selection == 0 else 'J'
            break

    # --- NETWORK LINK PANELS ---
    if role == 'H':
        local_ip = get_local_ip()
        generated_key = f"{local_ip}:5555"
        
        draw_landing_page(stdscr, total_y, total_x, current_selection, action_panel='HOST', host_ip_key=generated_key, status_text="WAITING FOR RECEIVER INTERFACE TO MATCH KEY...")
        
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(('0.0.0.0', 5555))
        server.listen(1)
        
        peer_socket, address = server.accept()
        server.close()

    else:
        curses.curs_set(1)  
        draw_landing_page(stdscr, total_y, total_x, current_selection, action_panel='JOIN')
        
        panel_y = 2 + len(LOGO) + 1 + 2 + 4
        input_y = panel_y + 4
        panel_width = 74
        panel_x = (total_x - panel_width) // 2
        input_x = panel_x + 20
        
        curses.echo()
        raw_key = stdscr.getstr(input_y, input_x, 50).decode('utf-8').strip()
        curses.noecho()
        curses.curs_set(0)
        
        if not raw_key or raw_key.lower() == '/quit':
            return
            
        if ":" in raw_key:
            target_ip, port_str = raw_key.split(":", 1)
            target_port = int(port_str) if port_str.isdigit() else 5555
        else:
            target_ip = raw_key
            target_port = 5555
            
        draw_landing_page(stdscr, total_y, total_x, current_selection, action_panel='JOIN', status_text="VERIFYING SECURITY KEY AND LINKING CORES...")
        
        try:
            peer_socket.connect((target_ip, target_port))
        except Exception:
            draw_landing_page(stdscr, total_y, total_x, current_selection, action_panel='JOIN', status_text="HANDSHAKE FAILURE: ADAPTER UNREACHABLE or KEY MISMATCH.")
            stdscr.getch()
            return

    # --- STATE 2: ACTIVE CHAT FRAMEWORK ---
    max_chars = total_x - 7  
    
    curses.curs_set(1)  
    stdscr.erase()
    stdscr.box()
    
    divider_y = total_y - 3
    stdscr.hline(divider_y, 1, curses.ACS_HLINE, total_x - 2)
    stdscr.addch(divider_y, 0, curses.ACS_LTEE)
    stdscr.addch(divider_y, total_x - 1, curses.ACS_RTEE)
    
    # Custom interface title header text
    stdscr.addstr(0, 2, " DirectPing LAN Chat Interface ")
    
    stdscr.addstr(divider_y, 2, f" Type your message (max {max_chars} characters) ")
    stdscr.refresh()

    chat_win = curses.newwin(total_y - 4, total_x - 2, 1, 1)
    input_win = curses.newwin(1, total_x - 2, total_y - 2, 1)
    
    # Custom welcome notification layout statement
    append_message(chat_win, "[+] Connected succesfully! Enjoy your stay!")
    draw_input_prompt(input_win)

    listener_thread = threading.Thread(target=receive_messages, args=(peer_socket, chat_win))
    listener_thread.daemon = True
    listener_thread.start()

    while True:
        draw_input_prompt(input_win)
        curses.echo()
        user_msg = input_win.getstr(0, 3, max_chars).decode('utf-8').strip()
        curses.noecho()
        
        if user_msg.lower() == '/quit':
            break
            
        if user_msg:
            try:
                peer_socket.send(user_msg.encode('utf-8'))
                append_message(chat_win, f"[You]: {user_msg}")
            except Exception:
                append_message(chat_win, "[!] Network frame dropped.")
                break

    peer_socket.close()

if __name__ == "__main__":
    curses.wrapper(directping_ui)
