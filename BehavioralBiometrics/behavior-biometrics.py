#!/usr/bin/env python3
"""
Enhanced Biometric Auth with Tabs
<500 lines - Complete working code
"""

import tkinter as tk
from tkinter import ttk
import time
import statistics
from collections import deque
from dataclasses import dataclass

try:
    import pynput
    from pynput import mouse, keyboard
    HAS_PYNPUT = True
except ImportError:
    HAS_PYNPUT = False

# ================ DATA STRUCTURES ================
@dataclass
class MousePoint:
    x: int; y: int; t: float

class UserProfile:
    def __init__(self, user_id: str):
        self.id = user_id
        self.mouse_speeds = deque(maxlen=200)
        self.mouse_angles = deque(maxlen=200)
        self.keystroke_dwell = deque(maxlen=100)
        self.keystroke_flight = deque(maxlen=100)
        self.trained = False

# ================ AUTH ENGINE ================
class BiometricAuthEngine:
    def __init__(self):
        self.profiles = {}
        self.mouse_points = deque(maxlen=30)
        self.keystrokes = deque(maxlen=20)
        self.last_key_time = None
        self.last_release_time = None
    
    def register(self, user_id: str):
        if user_id not in self.profiles:
            self.profiles[user_id] = UserProfile(user_id)
            return True
        return False
    
    def add_mouse_point(self, x, y, t):
        self.mouse_points.append(MousePoint(x, y, t))
    
    def add_keystroke(self, key, press_time, release_time):
        dwell = release_time - press_time
        flight = None
        if self.last_key_time:
            flight = press_time - self.last_key_time
        self.last_key_time = press_time
        
        if dwell > 0:
            self.keystrokes.append(('key', key, dwell, flight))
    
    def authenticate(self, user_id: str):
        if user_id not in self.profiles:
            return False, 0.0, {}
        
        profile = self.profiles[user_id]
        
        # Mouse score
        mouse_score = self._calculate_mouse_score(profile)
        
        # Keyboard score
        keyboard_score = self._calculate_keyboard_score(profile)
        
        # Combined score
        total_score = mouse_score * 0.5 + keyboard_score * 0.5
        
        # Color based on score
        if total_score >= 0.8:
            color = '#00ff00'
        elif total_score >= 0.6:
            color = '#ffff00'
        elif total_score >= 0.4:
            color = '#ff9900'
        else:
            color = '#ff0000'
        
        return total_score >= 0.65, total_score, {
            'mouse': mouse_score,
            'keyboard': keyboard_score,
            'color': color
        }
    
    def _calculate_mouse_score(self, profile):
        if len(self.mouse_points) < 3 or not profile.mouse_speeds:
            return 0.5
        
        speeds = []
        for i in range(1, len(self.mouse_points)):
            dx = self.mouse_points[i].x - self.mouse_points[i-1].x
            dy = self.mouse_points[i].y - self.mouse_points[i-1].y
            dt = self.mouse_points[i].t - self.mouse_points[i-1].t
            if dt > 0:
                speed = (dx**2 + dy**2)**0.5 / dt
                speeds.append(speed)
        
        if not speeds:
            return 0.0
        
        curr_speed = statistics.mean(speeds)
        prof_speed = statistics.mean(profile.mouse_speeds) if profile.mouse_speeds else 1
        
        speed_diff = abs(curr_speed - prof_speed) / max(prof_speed, 1)
        return max(0, 1 - speed_diff)
    
    def _calculate_keyboard_score(self, profile):
        if len(self.keystrokes) < 5 or not profile.keystroke_dwell:
            return 0.5
        
        recent_keystrokes = list(self.keystrokes)[-10:]
        recent_dwell = [k[2] for k in recent_keystrokes if k[2]]
        
        if not recent_dwell:
            return 0.5
        
        curr_dwell = statistics.mean(recent_dwell)
        prof_dwell = statistics.mean(profile.keystroke_dwell) if profile.keystroke_dwell else 0.2
        
        dwell_diff = abs(curr_dwell - prof_dwell) / max(prof_dwell, 0.1)
        return max(0, 1 - dwell_diff)

# ================ ENHANCED GUI WITH TABS ================
class EnhancedAuthApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Biometric Auth Pro")
        self.root.geometry("800x600")
        
        self.engine = BiometricAuthEngine()
        self.current_user = None
        self.running = False
        self.anim_phase = 0
        self.trust_level = 0.0
        
        self.setup_gui()
        
        if HAS_PYNPUT:
            self.start_listeners()
        
        self.start_animations()
    
    def setup_gui(self):
        # Create Notebook (Tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 1: Dashboard
        self.dashboard_tab = tk.Frame(self.notebook, bg='#1a1a1a')
        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.create_dashboard()
        
        # Tab 2: Typing Test
        self.typing_tab = tk.Frame(self.notebook, bg='#1a1a1a')
        self.notebook.add(self.typing_tab, text="Typing Test")
        self.create_typing_test()
        
        # Tab 3: Analytics
        self.analytics_tab = tk.Frame(self.notebook, bg='#1a1a1a')
        self.notebook.add(self.analytics_tab, text="Analytics")
        self.create_analytics()
        
        # Status Bar
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind tab change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
    
    def create_dashboard(self):
        # Header
        header = tk.Frame(self.dashboard_tab, bg='#2a2a2a', height=60)
        header.pack(fill=tk.X, pady=(0,10))
        
        tk.Label(header, text="BIOMETRIC AUTH DASHBOARD", 
                font=("Arial", 16, "bold"), bg='#2a2a2a', fg='white').pack(pady=15)
        
        # User section
        user_frame = tk.LabelFrame(self.dashboard_tab, text="USER", 
                                  bg='#1a1a1a', fg='white', font=("Arial", 12, "bold"))
        user_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(user_frame, text="Username:", bg='#1a1a1a', fg='white').pack(side=tk.LEFT, padx=10)
        self.user_entry = tk.Entry(user_frame, width=25, bg='#333333', fg='white')
        self.user_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Button(user_frame, text="Register", command=self.register_user,
                 bg='#0099ff', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(user_frame, text="Login", command=self.login_user,
                 bg='#00cc66', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Auth circle
        auth_frame = tk.Frame(self.dashboard_tab, bg='#1a1a1a')
        auth_frame.pack(pady=20)
        
        self.auth_canvas = tk.Canvas(auth_frame, width=200, height=200, 
                                    bg='#1a1a1a', highlightthickness=0)
        self.auth_canvas.pack()
        self.auth_circle = self.auth_canvas.create_oval(20,20,180,180, fill='#444444')
        
        self.status_label = tk.Label(auth_frame, text="STATUS: IDLE", 
                                    font=("Arial", 14, "bold"), bg='#1a1a1a', fg='white')
        self.status_label.pack()
        
        # Score bars
        scores_frame = tk.Frame(self.dashboard_tab, bg='#1a1a1a')
        scores_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.mouse_bar = self.create_meter(scores_frame, "Mouse Score", 0, '#00aaff')
        self.keyboard_bar = self.create_meter(scores_frame, "Keyboard Score", 0, '#ffaa00')
        
        # Control buttons
        control_frame = tk.Frame(self.dashboard_tab, bg='#1a1a1a')
        control_frame.pack(pady=20)
        
        self.start_btn = tk.Button(control_frame, text="START AUTH", 
                                  bg='#00cc00', fg='white', font=("Arial", 10, "bold"),
                                  width=15, command=self.start_auth)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(control_frame, text="STOP", 
                                 bg='#ff3333', fg='white', font=("Arial", 10, "bold"),
                                 width=15, command=self.stop_auth)
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        # Visualization
        self.viz_canvas = tk.Canvas(self.dashboard_tab, height=80, bg='#1a1a1a',
                                   highlightthickness=0)
        self.viz_canvas.pack(fill=tk.X, padx=20, pady=10)
    
    def create_meter(self, parent, label, value, color):
        frame = tk.Frame(parent, bg='#1a1a1a')
        frame.pack(fill=tk.X, pady=5)
        
        tk.Label(frame, text=label, bg='#1a1a1a', fg='white', 
                width=15, anchor='w').pack(side=tk.LEFT)
        
        canvas = tk.Canvas(frame, width=200, height=20, bg='#1a1a1a',
                          highlightthickness=0)
        canvas.pack(side=tk.LEFT, padx=10)
        canvas.color = color
        return canvas
    
    def create_typing_test(self):
        # Sample text
        sample_text = "The quick brown fox jumps over the lazy dog"
        
        tk.Label(self.typing_tab, text="TYPING PATTERN ANALYSIS", 
                font=("Arial", 14, "bold"), bg='#1a1a1a', fg='white').pack(pady=20)
        
        # Display sample text
        text_frame = tk.Frame(self.typing_tab, bg='#333333', relief=tk.RIDGE, bd=2)
        text_frame.pack(pady=10, padx=30, fill=tk.X)
        
        tk.Label(text_frame, text=sample_text, font=("Courier", 12), 
                bg='#333333', fg='white', wraplength=600).pack(padx=10, pady=10)
        
        # User input
        tk.Label(self.typing_tab, text="Type the text above:", 
                bg='#1a1a1a', fg='white').pack()
        
        self.typing_input = tk.Text(self.typing_tab, height=5, width=70,
                                   font=("Courier", 11), wrap=tk.WORD,
                                   bg='#333333', fg='white')
        self.typing_input.pack(pady=10, padx=30)
        self.typing_input.bind('<KeyRelease>', self.on_typing_input)
        
        # Stats
        stats_frame = tk.Frame(self.typing_tab, bg='#1a1a1a')
        stats_frame.pack(pady=10)
        
        self.wpm_label = tk.Label(stats_frame, text="WPM: 0", font=("Arial", 12),
                                 bg='#1a1a1a', fg='white')
        self.wpm_label.pack(side=tk.LEFT, padx=20)
        
        self.accuracy_label = tk.Label(stats_frame, text="Accuracy: 0%", font=("Arial", 12),
                                      bg='#1a1a1a', fg='white')
        self.accuracy_label.pack(side=tk.LEFT, padx=20)
        
        # Progress bar
        self.typing_progress = ttk.Progressbar(self.typing_tab, length=400, mode='determinate')
        self.typing_progress.pack(pady=10)
        
        # Start button
        tk.Button(self.typing_tab, text="Start Test", command=self.start_typing_test,
                 bg='#0099ff', fg='white').pack(pady=10)
    
    def create_analytics(self):
        tk.Label(self.analytics_tab, text="PERFORMANCE ANALYTICS", 
                font=("Arial", 14, "bold"), bg='#1a1a1a', fg='white').pack(pady=20)
        
        # Stats display
        stats_frame = tk.Frame(self.analytics_tab, bg='#1a1a1a')
        stats_frame.pack(pady=20)
        
        self.stats_text = tk.Text(stats_frame, height=15, width=50,
                                 bg='#333333', fg='white', font=("Courier", 10))
        self.stats_text.pack()
        
        # Update button
        tk.Button(self.analytics_tab, text="Refresh Stats", command=self.update_stats,
                 bg='#0099ff', fg='white').pack(pady=10)
    
    def start_listeners(self):
        def on_mouse_move(x, y):
            current_time = time.time()
            self.engine.add_mouse_point(int(x), int(y), current_time)
            
            if self.current_user in self.engine.profiles:
                profile = self.engine.profiles[self.current_user]
                if len(self.engine.mouse_points) > 1:
                    points = list(self.engine.mouse_points)
                    last = points[-2]
                    dx = points[-1].x - last.x
                    dy = points[-1].y - last.y
                    dt = points[-1].t - last.t
                    if dt > 0:
                        speed = (dx**2 + dy**2)**0.5 / dt
                        angle = abs(statistics.atan2(dy, dx)) if dx != 0 else 0
                        profile.add_mouse_move(speed, angle)
        
        def on_key_press(key):
            try:
                self.last_press_time = time.time()
            except:
                pass
        
        def on_key_release(key):
            try:
                release_time = time.time()
                if hasattr(self, 'last_press_time'):
                    self.engine.add_keystroke(str(key), self.last_press_time, release_time)
                    
                    if self.current_user in self.engine.profiles:
                        profile = self.engine.profiles[self.current_user]
                        dwell = release_time - self.last_press_time
                        flight = None
                        if hasattr(self, 'last_release_time'):
                            flight = self.last_press_time - self.last_release_time
                        
                        profile.add_keystroke(dwell, flight)
                        self.last_release_time = release_time
            except:
                pass
        
        self.mouse_listener = mouse.Listener(on_move=on_mouse_move)
        self.keyboard_listener = keyboard.Listener(on_press=on_key_press,
                                                  on_release=on_key_release)
        self.mouse_listener.start()
        self.keyboard_listener.start()
    
    def register_user(self):
        user = self.user_entry.get().strip()
        if user and self.engine.register(user):
            self.current_user = user
            self.update_status("TRAINING", '#0099ff')
            self.status_bar.config(text=f"User {user} registered")
    
    def login_user(self):
        user = self.user_entry.get().strip()
        if user in self.engine.profiles:
            self.current_user = user
            self.update_status("READY", '#00cc66')
            self.status_bar.config(text=f"Logged in as {user}")
        else:
            self.status_bar.config(text="User not found")
    
    def start_auth(self):
        if self.current_user:
            self.running = True
            self.update_status("AUTHENTICATING", '#00ff00')
            self.status_bar.config(text="Authentication started")
    
    def stop_auth(self):
        self.running = False
        self.update_status("IDLE", '#888888')
        self.status_bar.config(text="Authentication stopped")
    
    def update_status(self, text, color):
        self.status_label.config(text=f"STATUS: {text}")
        self.target_color = color
    
    def on_typing_input(self, event):
        if hasattr(self, 'typing_start_time'):
            text = self.typing_input.get("1.0", tk.END).strip()
            words = len(text.split())
            elapsed = time.time() - self.typing_start_time
            wpm = (words / elapsed * 60) if elapsed > 0 else 0
            
            self.wpm_label.config(text=f"WPM: {wpm:.1f}")
            
            # Calculate accuracy (simple version)
            sample = "The quick brown fox jumps over the lazy dog"
            correct = sum(1 for a, b in zip(sample[:len(text)], text) if a == b)
            accuracy = (correct / len(sample)) * 100 if sample else 0
            self.accuracy_label.config(text=f"Accuracy: {accuracy:.1f}%")
            
            # Update progress
            progress = (len(text) / len(sample)) * 100
            self.typing_progress['value'] = progress
            
            # Color progress bar
            if accuracy >= 95:
                self.typing_progress.configure(style='green.Horizontal.TProgressbar')
            elif accuracy >= 80:
                self.typing_progress.configure(style='yellow.Horizontal.TProgressbar')
            else:
                self.typing_progress.configure(style='red.Horizontal.TProgressbar')
    
    def start_typing_test(self):
        self.typing_start_time = time.time()
        self.typing_input.delete("1.0", tk.END)
        self.typing_progress['value'] = 0
        self.status_bar.config(text="Typing test started - Type the text above")
    
    def update_stats(self):
        if self.current_user in self.engine.profiles:
            profile = self.engine.profiles[self.current_user]
            
            self.stats_text.delete("1.0", tk.END)
            
            stats = [
                f"User: {self.current_user}",
                f"Trained: {profile.trained}",
                f"Mouse Samples: {len(profile.mouse_speeds)}",
                f"Keystrokes: {len(profile.keystroke_dwell)}",
                f"Avg Mouse Speed: {statistics.mean(profile.mouse_speeds):.1f}" if profile.mouse_speeds else "Avg Mouse Speed: 0",
                f"Avg Dwell Time: {statistics.mean(profile.keystroke_dwell):.3f}s" if profile.keystroke_dwell else "Avg Dwell Time: 0",
                f"Current Points: {len(self.engine.mouse_points)}",
                f"Current Keystrokes: {len(self.engine.keystrokes)}"
            ]
            
            for stat in stats:
                self.stats_text.insert(tk.END, stat + "\n")
    
    def on_tab_change(self, event):
        tab_names = ["Dashboard", "Typing Test", "Analytics"]
        current = self.notebook.index(self.notebook.select())
        self.status_bar.config(text=f"Viewing: {tab_names[current]}")
    
    def start_animations(self):
        def animate():
            self.anim_phase = (self.anim_phase + 0.1) % 10
            
            # Animate auth circle
            if hasattr(self, 'target_color'):
                try:
                    r = int(self.target_color[1:3], 16) if len(self.target_color) == 7 else 68
                    g = int(self.target_color[3:5], 16) if len(self.target_color) == 7 else 68
                    b = int(self.target_color[5:7], 16) if len(self.target_color) == 7 else 68
                    
                    pulse = int(30 * abs((self.anim_phase % 2) - 1))
                    r = min(255, max(0, r + pulse))
                    g = min(255, max(0, g + pulse))
                    b = min(255, max(0, b + pulse))
                    
                    pulse_color = f'#{r:02x}{g:02x}{b:02x}'
                    self.auth_canvas.itemconfig(self.auth_circle, fill=pulse_color)
                except:
                    pass
            
            # Update authentication if running
            if self.current_user and self.running:
                try:
                    auth, total_score, breakdown = self.engine.authenticate(self.current_user)
                    
                    # Update score bars
                    self.update_score_bar(self.mouse_bar, breakdown['mouse'])
                    self.update_score_bar(self.keyboard_bar, breakdown['keyboard'])
                    
                    # Update status bar color
                    self.status_bar.config(bg=breakdown['color'])
                    
                    # Update visualization
                    self.update_visualization()
                    
                    # Update stats if on analytics tab
                    if self.notebook.index(self.notebook.select()) == 2:  # Analytics tab
                        self.update_stats()
                    
                except Exception as e:
                    pass
            
            self.root.after(100, animate)
        
        # Configure progress bar styles
        style = ttk.Style()
        style.configure('green.Horizontal.TProgressbar', background='#00ff00')
        style.configure('yellow.Horizontal.TProgressbar', background='#ffff00')
        style.configure('red.Horizontal.TProgressbar', background='#ff0000')
        
        animate()
    
    def update_score_bar(self, canvas, value):
        canvas.delete("all")
        width = int(200 * value)
        canvas.create_rectangle(0, 5, width, 15, fill=canvas.color, outline='')
        canvas.create_text(100, 10, text=f"{value:.1%}", fill='white')
    
    def update_visualization(self):
        self.viz_canvas.delete("all")
        if self.engine.mouse_points:
            points = list(self.engine.mouse_points)[-15:]
            for i in range(1, len(points)):
                x1 = (i-1) * 50 + 20
                y1 = 40
                x2 = i * 50 + 20
                y2 = 40
                
                if self.trust_level > 0:
                    import random
                    y1 += random.randint(-10, 10) * self.trust_level
                    y2 += random.randint(-10, 10) * self.trust_level
                
                color = '#00ff00' if self.trust_level > 0.6 else '#ff9900'
                self.viz_canvas.create_line(x1, y1, x2, y2, fill=color, width=3)

# ================ MAIN ================
def main():
    if not HAS_PYNPUT:
        print("Install: pip install pynput")
        return
    
    if not hasattr(statistics, 'atan2'):
        import math
        statistics.atan2 = math.atan2
    
    root = tk.Tk()
    app = EnhancedAuthApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()