"""
When Death Comes — windowed, choice-based game engine
HOW TO USE:
- Run this file directly (Python 3.10+).
"""
import json, os, random, textwrap, tkinter as tk
from tkinter import messagebox, ttk
# Engine configuration
APP_TITLE = "When Death Comes"
WIDTH, HEIGHT = 860, 640
WRAP = 78
SAVE_PATH = "when_death_comes_save.json"
DEFAULT_SEED = None

DISCLOSURE = (
    "This game contains mature themes including violence, drug use, "
    "suicidal thoughts, self-harm, strong language, and depictions of trauma and mental illness. "
    "It is a work of fiction, but it portrays struggles that many veterans and others face in reality. "
    "Player discretion is strongly advised. If you are experiencing suicidal thoughts, please know you are "
    "not alone—support is available. In the U.S., dial 988 for the Suicide & Crisis Lifeline (press 1 for "
    "the Veterans Crisis Line). If outside the U.S., please seek your local crisis hotline immediately."
)
# Game state
class GameState:
    def __init__(self):
        self.current_scene_id = "DISCLOSURE"
        self.rng = random.Random(DEFAULT_SEED)
# UI
class GameUI(tk.Tk):
    def __init__(self, state: GameState):
        super().__init__()
        self.state = state
        self.title(APP_TITLE)
        self.geometry(f"{WIDTH}x{HEIGHT}")
        self.minsize(680, 520)
#Fonts
        self.font_title = ("Segoe UI", 16, "bold")
        self.font_text = ("Consolas", 12)
        self.font_button = ("Segoe UI", 12)
#Layout
        self._build_menu_bar()
        self._build_text_frame()
        self._build_choice_bar()
#Keyboard bindings
        for n in ("1","2","3","4"):
            self.bind(f"<Key-{n}>", lambda e, k=n: self._press_choice(k))
        self.bind("<Return>", lambda e: self._press_choice("1"))
        self.bind("<Escape>", self._open_menu_popup)

#Start
        self.show_scene(self.state.current_scene_id)
#Build UI
    def _build_menu_bar(self):
        frm = tk.Frame(self); frm.pack(side="top", fill="x")
        self.lbl_title = tk.Label(frm, text=APP_TITLE, font=self.font_title, anchor="w")
        self.lbl_title.pack(side="left", padx=6, pady=6)
        tk.Button(frm, text="☰", command=self._open_menu_popup).pack(side="right", padx=6, pady=6)

    def _build_text_frame(self):
        outer = tk.Frame(self); outer.pack(side="top", fill="both", expand=True, padx=10, pady=8)
        self.text = tk.Text(outer, wrap="word", font=self.font_text, state="disabled", height=20)
        vsb = ttk.Scrollbar(outer, command=self.text.yview)
        self.text.configure(yscrollcommand=vsb.set)
        self.text.pack(side="left", fill="both", expand=True); vsb.pack(side="right", fill="y")

    def _build_choice_bar(self):
        frm = tk.Frame(self); frm.pack(side="bottom", fill="x", padx=10, pady=6)
        self.choice_buttons = [
            tk.Button(frm, text=f"{i+1}.", font=self.font_button,
                      command=lambda k=str(i+1): self._press_choice(k))
            for i in range(4)
        ]
        for b in self.choice_buttons: b.pack(side="left", expand=True, fill="x", padx=4)
#Menu
    def _open_menu_popup(self, _=None):
        menu = tk.Toplevel(self); menu.title("Menu"); menu.geometry("200x180"); menu.resizable(False, False)
        for lbl, cmd in [("Save", self._save), ("Load", self._load), ("Reset", self._reset), ("Close", menu.destroy)]:
            tk.Button(menu, text=lbl, width=15, command=lambda c=cmd: (c(), menu.destroy() if c!=menu.destroy else None)).pack(pady=6)

    def _save(self):
        data = {"scene": self.state.current_scene_id}
        with open(SAVE_PATH, "w", encoding="utf-8") as f: json.dump(data, f)
        messagebox.showinfo("Saved", f"Game saved to {SAVE_PATH}")

    def _load(self):
        if not os.path.exists(SAVE_PATH): return messagebox.showwarning("Load", "No save file found.")
        with open(SAVE_PATH, "r", encoding="utf-8") as f: data = json.load(f)
        self.state.current_scene_id = data.get("scene", "SCENE_1")
        self.show_scene(self.state.current_scene_id)

    def _reset(self): self.state.__init__(); self.show_scene("DISCLOSURE")
# Scene handling
    def show_scene(self, scene_id: str):
        if scene_id == "DISCLOSURE": return self._show_disclosure()
        scene = SCENES.get(scene_id)
        if not scene: return self._write(f"[ERROR] Scene '{scene_id}' not found.\n")
        self.state.current_scene_id = scene_id

        self.lbl_title.config(text=f"{scene.get('title',scene_id)} — ({scene_id})")
        self._write(self._wrap(scene.get("text","")))
# endings
        if scene.get("ending"):
            self._append("\n\n— GAME OVER —" if scene["ending"]=="death" else "\n\n— VICTORY —")
            for i,b in enumerate(self.choice_buttons):
                if i==0: b.config(text="1. Continue (Restart)", state="normal", command=lambda: self._goto("SCENE_1"))
                else: b.config(text="", state="disabled")
            return
# show choices
        choices = scene.get("choices",[])
        while len(choices)<4: choices.append({"key":str(len(choices)+1),"label":"","next":None})
        for b,ch in zip(self.choice_buttons,choices):
            lbl = ch.get("label","")
            if lbl: b.config(text=f"{ch.get('key')}. {lbl}", state="normal", command=lambda ch=ch:self._choose(ch))
            else: b.config(text="", state="disabled")

    def _choose(self, choice: dict):
        next_id = choice.get("next")
        if next_id: self.show_scene(next_id)
        else: self._append("\n\n[No path defined for that choice.]")

    def _press_choice(self, key:str):
        idx = int(key)-1
        if 0<=idx<len(self.choice_buttons):
            btn = self.choice_buttons[idx]
            if btn.cget("state")=="normal" and btn.cget("text"): btn.invoke()
 #Text handling
    def _wrap(self,text): return "\n".join(l for para in text.split("\n") for l in (textwrap.wrap(para, WRAP) if para.strip() else [""]))
    def _write(self,text): self.text.config(state="normal"); self.text.delete("1.0","end"); self.text.insert("end",text); self.text.config(state="disabled"); self.text.see("end")
    def _append(self,text): self.text.config(state="normal"); self.text.insert("end",text); self.text.config(state="disabled"); self.text.see("end")

    def _show_disclosure(self):
        self.lbl_title.config(text="Content Warning")
        self._write(self._wrap(DISCLOSURE)+"\n\nPress 1 to Continue or 2 to Exit.")
        for i,b in enumerate(self.choice_buttons):
            if i==0: b.config(text="1. Continue", state="normal", command=lambda: self._goto("SCENE_1"))
            elif i==1: b.config(text="2. Exit", state="normal", command=self.destroy)
            else: b.config(text="", state="disabled")

    def _goto(self,scene_id:str): self.show_scene(scene_id)  
# Scenes/ Game content
SCENES = {
    "SCENE_1": {
        "id": "SCENE_1",
        "title": "The Room",
        "text": (
            "You sit hunched in a worn desk chair, the faint creak of the joints echoing in the silence. "
            "The room around you is swallowed in darkness, curtains drawn tight against the world outside. "
            "The only light comes from the pale glow of your laptop’s home screen, casting long, cold shadows across the cluttered desk.\n\n"
            "Your eyes drift over the objects before you—each one a mirror of your unrest. The phone, its black screen reflecting your hollow stare, "
            "promises noise and distraction. The laptop, humming softly, offers a world to escape into, if only for a moment. And then, resting heavily "
            "against the wood, the 1911 .45 ACP, its dull steel frame seeming to breathe with quiet menace.\n\n"
            "Your chest tightens. Memories surge—decisions made, lives lost, nights you can’t forget. The weight of them presses down until you feel "
            "suffocated by your own thoughts.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Exit the game.", "next": "2A"},
            {"key": "2", "label": "Stand up and leave the room. Maybe the air outside will feel different.", "next": "2B"},
            {"key": "3", "label": "Turn to the laptop. Drown your thoughts for a while.", "next": "2C"},
            {"key": "4", "label": "Pick up the phone. Anything to fill the silence.", "next": "2D"},
        ],
    },
    "2A": {
        "id": "2A",
        "title": "The Gun",
        "text": (
            "You grab the gun. Cold steel against your temple. Memories surge—bombs dropped, rows of bodies, the desert heat, "
            "the smell of burning rubber and waste. But also faces you helped, loved ones, duty not for yourself.\n\n"
            "This gives you pause. What do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Pull the trigger.", "next": "END_SELF"},
            {"key": "2", "label": "Put the gun down.", "next": "SCENE_1"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "END_SELF": {
        "id": "END_SELF",
        "title": "Game Over – Self-Inflicted",
        "text": "The shot splits the silence. Echoes fade. Night ends here.",
        "ending": "death",
    },
    "2B": {
        "id": "2B",
        "title": "The Hallway",
        "text": (
            "You push back from the desk and stand; the chair scrapes. The hallway stretches ahead, dark and still; "
            "the air is stale and faintly metallic. Every creak reminds you that you are alone, yet not at ease.\n\n"
            "Your first thought was to step outside—but as you pause, other possibilities come to mind.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Continue forward toward the door.", "next": "3A"},
            {"key": "2", "label": "Slip into the bathroom.", "next": "3B"},
            {"key": "3", "label": "Flick on the hallway lights.", "next": "3C"},
            {"key": "4", "label": "Go back for the gun.", "next": "3D"},
        ],
    },
    "2C": {
        "id": "2C",
        "title": "The Laptop",
        "text": (
            "Your eyes drift to the laptop. The screen’s glow feels colder now but familiar—like an old friend you only visit to forget. "
            "You open Steam, the library scrolling by like a digital escape hatch.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Close the laptop. (Back to the gun.)", "next": "2A"},
            {"key": "2", "label": "Boot up a horror game.", "next": "3E"},
            {"key": "3", "label": "Load into a first-person shooter.", "next": "3F"},
            {"key": "4", "label": "Turn away. The laptop can’t save you.", "next": "SCENE_1"},
        ],
    },
    "2D": {
        "id": "2D",
        "title": "The Phone",
        "text": (
            "You pick up your phone; its cold glass lights the room. Notifications blink—news, promotions, distant lives. "
            "You scroll, searching for anything to drown the silence in your head.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Exit the game (back to the gun).", "next": "2A"},
            {"key": "2", "label": "Open your messages.", "next": "3G"},
            {"key": "3", "label": "Scroll social media.", "next": "3H"},
            {"key": "4", "label": "Put the phone down.", "next": "SCENE_1"},
        ],
    },
    "3A": {
        "id": "3A",
        "title": "Outside",
        "text": (
            "You slide open the door; the night air is cool and sharp. Crickets hum in the dark. "
            "For a moment, stillness feels cleansing—until memory creeps back in.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Look toward the woodline.", "next": "4A"},
            {"key": "2", "label": "Sit on the porch steps and breathe.", "next": "4B"},
            {"key": "3", "label": "Turn back inside. The night isn’t enough.", "next": "SCENE_1"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "3B": {
        "id": "3B",
        "title": "Bathroom",
        "text": (
            "You flick on the weak light. The mirror reflects tired, red-rimmed eyes. Behind it, the medicine cabinet hums with possibility. "
            "On the counter: a toothbrush, a razor, and an unopened bottle of painkillers.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Take a pill. If nothing else, warmth.", "next": "4C"},
            {"key": "2", "label": "Stare into the mirror. Confront yourself.", "next": "4D"},
            {"key": "3", "label": "Pick up the razor—for hair or otherwise.", "next": "4E"},
            {"key": "4", "label": "Turn away and return to the hallway.", "next": "2B"},
        ],
    },
    "3C": {
        "id": "3C",
        "title": "Lights On",
        "text": (
            "Your fingers brush the switch; with a click the hallway blooms in harsh yellow light. Dust floats. The walls are bare—no photos, no anchors. "
            "Before you collect yourself, the lights begin to flicker.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Stay still. Watch and listen.", "next": "4F"},
            {"key": "2", "label": "Step deeper into the hallway.", "next": "4G"},
            {"key": "3", "label": "Call out. Demand to know who’s there.", "next": "4H"},
            {"key": "4", "label": "Shut the lights back off.", "next": "2B"},
        ],
    },
    "3D": {
        "id": "3D",
        "title": "With the Gun",
        "text": "You take the gun from the desk. Heavier than you remember; steadier than you feel. Where now?",
        "choices": [
            {"key": "1", "label": "Exit (return to the gun scene).", "next": "2A"},
            {"key": "2", "label": "Step into the hallway, armed.", "next": "4I"},
            {"key": "3", "label": "Put it back, force yourself to walk away.", "next": "2B"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "3E": {
        "id": "3E",
        "title": "Horror Game",
        "text": (
            "Static. Corridors. Whispers. Your heart races—not from the monsters on screen but from the darkness you recognize.\n\n"
            "Then—creak. The room’s door opens behind you."
        ),
        "choices": [
            {"key": "1", "label": "Spin around with the gun (if armed).", "next": "5O"},
            {"key": "2", "label": "Freeze and listen.", "next": "5P"},
            {"key": "3", "label": "Alt-F4 and turn to face the door.", "next": "5Q"},
            {"key": "4", "label": "Ignore it and keep playing.", "next": "5R"},
        ],
    },
    "3F": {
        "id": "3F",
        "title": "Outshoot the Ghosts",
        "text": (
            "Gunfire crackles. Muzzle flashes light ruined streets. Your hands remember the weight of a rifle. Faces blur into real ones you’ve seen before.\n\n"
            "Then—creak. The room’s door opens behind you."
        ),
        "choices": [
            {"key": "1", "label": "Whip around with combat instinct (if armed).", "next": "5O"},
            {"key": "2", "label": "Freeze and listen.", "next": "5P"},
            {"key": "3", "label": "Alt-Tab out and face it.", "next": "5Q"},
            {"key": "4", "label": "Keep playing; drown it out.", "next": "5R"},
        ],
    },
    "3G": {
        "id": "3G",
        "title": "Messages",
        "text": (
            "Conversations stretch back months, years. One name burns under your thumb—someone who mattered, who might still.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Exit the game (back to the gun).", "next": "2A"},
            {"key": "2", "label": "Draft a message. Risk the silence.", "next": "4L"},
            {"key": "3", "label": "Scroll past. You can’t open that wound.", "next": "3H"},
            {"key": "4", "label": "Put the phone down.", "next": "SCENE_1"},
        ],
    },
    "3H": {
        "id": "3H",
        "title": "Social Media",
        "text": (
            "The feed scrolls endlessly: faces, arguments, jokes, pain, joy—none of it touching you. "
            "Smiles and uniforms blur; your chest aches.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Exit the game (back to the gun).", "next": "2A"},
            {"key": "2", "label": "Open XXX. Easier than thinking.", "next": "4M"},
            {"key": "3", "label": "Keep scrolling. Lose yourself.", "next": "4N"},
            {"key": "4", "label": "Shut the phone off.", "next": "SCENE_1"},
        ],
    },
    "4A": {
        "id": "4A",
        "title": "The Woodline",
        "text": "Wet grass chills your feet. Shapes move between branches. Eyes blink back at you. The night holds its breath.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Approach the woods.", "next": "5A"},
            {"key": "2", "label": "Retreat quickly to the room.", "next": "SCENE_1"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4B": {
        "id": "4B",
        "title": "Porch Breath",
        "text": "You sink onto the steps and breathe. The quiet feels fragile—like a bubble ready to burst.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Close your eyes and sit with the quiet.", "next": "5B"},
            {"key": "2", "label": "Breathing won’t help. Head back inside.", "next": "3A"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4C": {
        "id": "4C",
        "title": "The Pill",
        "text": "Warmth. Softness. Sleep pulls you under.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "4D": {
        "id": "4D",
        "title": "Mirror Confrontation",
        "text": "Your reflection flickers, lips whispering words you buried long ago: “You don’t deserve to be here.”\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Smash the mirror.", "next": "5C"},
            {"key": "2", "label": "Step closer—hand to the glass.", "next": "5D"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4E": {
        "id": "4E",
        "title": "Razor’s Edge",
        "text": "Weightless in your hand. Grooming—or something darker?\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Press it to your skin.", "next": "5E"},
            {"key": "2", "label": "Shave your overgrown hair. Reclaim control.", "next": "5F"},
            {"key": "3", "label": "Put it back. Walk away.", "next": "2B"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4F": {
        "id": "4F",
        "title": "Stillness",
        "text": (
            "You stand motionless as the lights flicker faster, shadows strobing across the walls. "
            "For an instant, you see figures—uniforms of the slaughtered, helmets, blank faces with lifeless eyes—standing shoulder to shoulder. "
            "Then they charge.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Drop to your knees. Submit.", "next": "5G"},
            {"key": "2", "label": "Stand your ground.", "next": None,
             "random_outcomes": [{"next": "5H", "weight": 0.5}, {"next": "5G", "weight": 0.5}]},
            {"key": "3", "label": "Run back to your room.", "next": "SCENE_1"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4G": {
        "id": "4G",
        "title": "Confront the Hallway",
        "text": (
            "You force yourself forward. The door slams; the bulb bursts, glass raining down. "
            "Hands—cold and many—grip your arms, your legs, your throat, pulling you into the floorboards. "
            "They don’t stop when you go limp."
        ),
        "ending": "death",
    },
    "4H": {
        "id": "4H",
        "title": "The Call",
        "text": "Your voice cracks the silence. At first, no reply. Then: your name, whispered in a dead comrade’s voice.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Answer the voice.", "next": "5I"},
            {"key": "2", "label": "Deny it. Shut the lights off.", "next": "2B"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4I": {
        "id": "4I",
        "title": "Armed Hallway",
        "text": (
            "You step back into the hallway, the pistol firm in your grip. Rust and something rotten hang in the air. "
            "Shadows cling to corners. The floor groans like distant gunfire."
        ),
        "choices": [
            {"key": "1", "label": "Advance down the hallway with your gun raised.", "next": "5K"},
            {"key": "2", "label": "Check the bathroom first.", "next": "5L"},
            {"key": "3", "label": "Flick the switch and face whatever comes.", "next": "5M"},
            {"key": "4", "label": "Turn back toward the room.", "next": "5N"},
        ],
    },
    "4J": {
        "id": "4J",
        "title": "Consumed by Horror",
        "text": "You keep playing until reality blurs. Then—creak. The door opens behind you.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Spin with the gun—instinct.", "next": "5O"},
            {"key": "2", "label": "Freeze and listen.", "next": "5P"},
            {"key": "3", "label": "Alt-F4 and face the door.", "next": "5Q"},
            {"key": "4", "label": "Ignore it. Keep playing.", "next": "5R"},
        ],
    },
    "4K": {
        "id": "4K",
        "title": "Outshoot the Ghosts",
        "text": "Enemies drop, respawn, drop again; faces blur into real ones. Then—creak. The door opens behind you.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Whip around with combat instinct.", "next": "5O"},
            {"key": "2", "label": "Freeze and listen.", "next": "5P"},
            {"key": "3", "label": "Alt-Tab out and face it.", "next": "5Q"},
            {"key": "4", "label": "Keep playing. Drown it out.", "next": "5R"},
        ],
    },
    "4L": {
        "id": "4L",
        "title": "The Message",
        "text": "Your thumb hovers over Send. The door opens behind you.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Hit send immediately.", "next": "5Q"},
            {"key": "2", "label": "Look up and face the door.", "next": "5Q"},
            {"key": "3", "label": "Freeze, phone clutched tight.", "next": "5R"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4M": {
        "id": "4M",
        "title": "XXX Escape",
        "text": "You open the site you swore you’d deleted. Easier than thinking—until the screen darkens. Emptier than before.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Exit the game.", "next": "2A"},
            {"key": "2", "label": "Keep going. Numb it all out.", "next": "5R"},
            {"key": "3", "label": "Put the phone down.", "next": "SCENE_1"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "4N": {
        "id": "4N",
        "title": "Social Media Spiral",
        "text": "Hours pass. In the black border of the screen, your reflection stares—unblinking, out of sync.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Exit the game.", "next": "2A"},
            {"key": "2", "label": "Keep scrolling. Nothing matters anyway.", "next": "5R"},
            {"key": "3", "label": "Put the phone down.", "next": "SCENE_1"},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "5A": {
        "id": "5A",
        "title": "Into the Woods",
        "text": "Eyes open in the treeline. Claws tear. Your scream drowns beneath gnashing teeth.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "5B": {
        "id": "5B",
        "title": "The Breath",
        "text": "You breathe. Warmth: a hand on your shoulder. Do you trust it until morning?",
        "choices": [
            {"key": "1", "label": "Look back toward the woodline.", "next": "4A"},
            {"key": "2", "label": "Hold onto this warmth until dawn.", "next": "6A"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "5C": {
        "id": "5C",
        "title": "Mirror Smash",
        "text": "Glass multiplies your grin. Shards bite and drag you in; reflections hold you fast.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "5D": {
        "id": "5D",
        "title": "Mirror Touch",
        "text": "The surface ripples. Icy fingers seize your wrist. “Trade places.”",
        "choices": [
            {"key": "1", "label": "Continue…", "next": None,
             "random_outcomes": [{"next": "5D_DEATH", "weight": 0.5}, {"next": "SCENE_1", "weight": 0.5}]},
            {"key": "2", "label": "", "next": None},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "5D_DEATH": {
        "id": "5D_DEATH",
        "title": "Replaced by Your Reflection",
        "text": "You’re dragged into cold black. Your body steps out, wipes its wrist, and leaves you falling.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "5E": {
        "id": "5E",
        "title": "Razor Exit",
        "text": "Warmth spills down your arm. Porcelain runs red.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "5F": {
        "id": "5F",
        "title": "Razor Control",
        "text": "Hair falls like dead grass; a different man stares back.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Keep cutting until there’s nothing left.", "next": "6B"},
            {"key": "2", "label": "Finish and return to the room.", "next": "SCENE_1"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "5G": {
        "id": "5G",
        "title": "Trampled by the Fallen",
        "text": "You kneel as the horde hits. Ribs snap. Skull crushes. Boots drum until you are only silence.",
        "ending": "death",
    },
    "5H": {
        "id": "5H",
        "title": "Stand Ground (Success)",
        "text": (
            "You plant your feet and swing. Knuckles split, helmets crack, shadows scream and dissolve. "
            "Silence returns; the hallway watches you breathe.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Push deeper into the darkness.", "next": "6C"},
            {"key": "2", "label": "Retreat into your room.", "next": "SCENE_1"},
            {"key": "3", "label": "Head outside.", "next": "3A"},
            {"key": "4", "label": "Call out into the silence.", "next": "6D"},
        ],
    },
    "5I": {
        "id": "5I",
        "title": "Claimed by the Past",
        "text": "You answer. A familiar corpse rushes from the dark. You don’t survive the impact.",
        "ending": "death",
    },
    "5J": {
        "id": "5J",
        "title": "Armed Exit",
        "text": "You lift the gun to your temple. One clean motion.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "5K": {
        "id": "5K",
        "title": "Armed Advance",
        "text": (
            "You creep forward, gun raised. The hall stretches; the lights flicker—packed with hollow-eyed soldiers for a heartbeat, then empty again. "
            "Your pulse hammers. What now?"
        ),
        "choices": [
            {"key": "1", "label": "Kick open the nearest door.", "next": "6E"},
            {"key": "2", "label": "Keep moving to the front door.", "next": "3A"},
            {"key": "3", "label": "Fire into the hallway.", "next": "6F"},
            {"key": "4", "label": "Retreat to your room.", "next": "SCENE_1"},
        ],
    },
    "5L": {
        "id": "5L",
        "title": "Armed Bathroom",
        "text": (
            "Weak light. Cracked tile. Your reflection—tired, the gun hanging at your side like an accusation. "
            "On the counter: toothbrush, razor, unopened painkillers.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Take a pill.", "next": "4C"},
            {"key": "2", "label": "Raise the gun and stare into the mirror.", "next": "5C"},
            {"key": "3", "label": "Pick up the razor.", "next": "5E"},
            {"key": "4", "label": "Back out to the hallway.", "next": "4I"},
        ],
    },
    "5M": {
        "id": "5M",
        "title": "Buried in the War",
        "text": (
            "Light sears your vision. Walls gone. Desert returns—sand black, horizon torn by explosions. "
            "Boots and bullets; hands from the earth pull you under. The war claims you at last."
        ),
        "ending": "death",
    },
    "5N": {
        "id": "5N",
        "title": "Swallowed by the House",
        "text": "You spin for the room—but the door is gone. The wall swallows you screaming into the void.",
        "ending": "death",
    },
    "5O": {
        "id": "5O",
        "title": "Gun Reflex",
        "text": (
            "BANG! Smoke curls from the barrel. The wall bears the scar—but no intruder stands there. "
            "In your screen’s reflection, something moves in the doorway. When you turn, the door is shut.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Check the doorway (careful).", "next": "6G"},
            {"key": "2", "label": "Sit back down; investigate the reflection.", "next": "6F"},
            {"key": "3", "label": "Fire again to be sure.", "next": "6H"},
            {"key": "4", "label": "Drop the gun; you don’t trust yourself.", "next": "2B"},
        ],
    },
    "5P": {
        "id": "5P",
        "title": "Broken by the Unseen",
        "text": "You don’t move. Don’t breathe. Hot breath brushes your neck—“Mine.” Hands twist—silence.",
        "ending": "death",
    },
    "5Q": {
        "id": "5Q",
        "title": "Confront",
        "text": (
            "You turn to face whatever stands behind you. The door is open. A figure waits—hollow eyes, twisted jaw, chest blown open "
            "just like you remember.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Raise the gun and fire.", "next": "6I"},
            {"key": "2", "label": "Lower the gun. Face it without fear.", "next": "6J"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "5R": {
        "id": "5R",
        "title": "Consumed by the Distraction",
        "text": "You keep playing. Keep scrolling. Cold fingers slip around your throat; the screen’s glow is the last thing you see.",
        "ending": "death",
    },
    "6A": {
        "id": "6A",
        "title": "Sunrise Victory",
        "text": "The horizon bleeds pale gold. The hand is gone. You’re alive—this time.\n\n— VICTORY —",
    },
    "6B": {
        "id": "6B",
        "title": "Razor Death",
        "text": "Porcelain runs red. The grin in the mirror isn’t yours anymore.\n\nYou didn’t survive the night.",
        "ending": "death",
    },
    "6C": {
        "id": "6C",
        "title": "The Darkness Ahead",
        "text": (
            "You step forward, deeper into the house’s throat. Every footfall echoes like artillery; the walls tremble with your defiance. "
            "Something heavy presses from the other side; the air grows colder, the shadows recoil—slightly.\n\nWhat do you do?"
        ),
        "choices": [
            {"key": "1", "label": "Keep pressing forward. Force the house to show its hand.",
             "next": None, "random_outcomes": [{"next": "7A", "weight": 0.5}, {"next": "7B", "weight": 0.5}]},
            {"key": "2", "label": "Open yourself to the dark. Listen to it.",
             "next": None, "random_outcomes": [{"next": "7C", "weight": 0.5}, {"next": "7B", "weight": 0.5}]},
            {"key": "3", "label": "Call out and challenge it directly.", "next": "7B"},
            {"key": "4", "label": "Retreat (catch your breath).", "next": "SCENE_1"},
        ],
    },
    "6D": {
        "id": "6D",
        "title": "The Call Defied",
        "text": "You roar into the silence until your throat burns. The echoes return in many voices—all yours: “Your choice.”\n\nWhat now?",
        "choices": [
            {"key": "1", "label": "Give in to their judgment.", "next": "7C"},
            {"key": "2", "label": "Fight the shadows; only one survives.",
             "next": None, "random_outcomes": [{"next": "7A", "weight": 0.5}, {"next": "7B", "weight": 0.5}]},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "6E": {
        "id": "6E",
        "title": "Mauled in the Dark",
        "text": "You kick the door; teeth flicker in the black. Your shot goes wide. You never leave the room.",
        "ending": "death",
    },
    "6F": {
        "id": "6F",
        "title": "Reflection Shot",
        "text": "Another blast. The laptop erupts in sparks; the doorway figure dissolves into smoke. You’re alive—shaken.",
        "enter_effects": {"laptop_destroyed": True},
        "choices": [
            {"key": "1", "label": "Turn back to the desk.", "next": "SCENE_1"},
            {"key": "2", "label": "It’s time to face everything.", "next": "4I"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "6G": {
        "id": "6G",
        "title": "Death From Behind",
        "text": "You edge toward the door to check. Hands seize your skull from behind; one crack ends the night.",
        "ending": "death",
    },
    "6H": {
        "id": "6H",
        "title": "Arrested Victory (Setup)",
        "text": "Sirens. Boots. The front door bursts. Red and blue flood the walls. “DROP THE WEAPON!” Dozens of muzzles find you.\n\nWhat do you do?",
        "choices": [
            {"key": "1", "label": "Surrender. Drop the gun; fall to your knees.", "next": "7E"},
            {"key": "2", "label": "Fight. Raise the weapon.", "next": "7D"},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "6I": {
        "id": "6I",
        "title": "Death by the Past",
        "text": "You fire into the wound that killed it. It smiles, surges, and tears you open. Night ends here.",
        "ending": "death",
    },
    "6J": {
        "id": "6J",
        "title": "Domination Victory",
        "text": "You lower the gun. The corpse straightens; the wound seals. Soldier faces soldier. It salutes—and fades.\n\n— VICTORY —",
    },
    "7A": {
        "id": "7A",
        "title": "Victory Through Fire",
        "text": (
            "You blast the shadows apart. Walls split; the floor cracks. When the smoke clears, the house is gone—only silence remains."
        ),
        "choices": [
            {"key": "1", "label": "Continue (reality crashes back).", "next": "6H"},
            {"key": "2", "label": "", "next": None},
            {"key": "3", "label": "", "next": None},
            {"key": "4", "label": "", "next": None},
        ],
    },
    "7B": {
        "id": "7B",
        "title": "Devoured by Pride",
        "text": "You demand the house face you. It does—flooding you with more than a man can fight.",
        "ending": "death",
    },
    "7C": {
        "id": "7C",
        "title": "Victory Through Compromise",
        "text": "You listen. The whispers become words—memories to carry, not enemies to kill. The air warms.\n\n— VICTORY —",
    },
    "7D": {
        "id": "7D",
        "title": "Killed by the Living",
        "text": "You raise the weapon. The muzzles flare. Louder than any battle. Then—silence.",
        "ending": "death",
    },
    "7E": {
        "id": "7E",
        "title": "Arrested, but Alive",
        "text": (
            "You let go; the gun clatters to the floor. Knees to tile; hands raised. Rough hands bind you—firm, living. "
            "Voices: “He’s still breathing. Get him help.” For the first time, you almost believe them.\n\n— VICTORY —"
        ),
    },
}
# Run the Game
if __name__=="__main__":
    GameUI(GameState()).mainloop()