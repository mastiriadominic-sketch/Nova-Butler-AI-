from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, RoundedRectangle
import os, time, json, threading, urllib.request, urllib.parse, webbrowser

SAVE = 'butler_save.json'
try:
    from plyer import tts, flashlight
except Exception:
    tts = flashlight = None

def battery():
    try: return open('/sys/class/power_supply/battery/capacity').read().strip() + '%'
    except Exception: return '--'

def ram():
    try:
        d = {}
        for line in open('/proc/meminfo'):
            k, v = line.split(':'); d[k] = int(v.split()[0])
        return str((d['MemTotal']-d.get('MemAvailable',0))*100//d['MemTotal']) + '%'
    except Exception: return '--'

def storage():
    try:
        s = os.statvfs('/storage/emulated/0')
        return str((s.f_blocks-s.f_bavail)*100//s.f_blocks) + '%'
    except Exception: return '--'

def open_app(package, fallback):
    try:
        from jnius import autoclass
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        act = PythonActivity.mActivity
        intent = act.getPackageManager().getLaunchIntentForPackage(package)
        if intent: act.startActivity(intent); return True
    except Exception:
        pass
    webbrowser.open(fallback); return False

class Orb(BoxLayout):
    def __init__(self, **kw):
        super().__init__(size_hint_y=None, height=150, **kw)
        self.t = 0
        Clock.schedule_interval(self.pulse, 0.08)
    def pulse(self, dt):
        self.t += dt
        size = 105 + 18 * abs(__import__('math').sin(self.t * 2))
        self.canvas.clear()
        with self.canvas:
            Color(0.45, 0.2, 1, 0.35)
            Ellipse(pos=(self.center_x-size*0.75, self.center_y-size*0.75), size=(size*1.5, size*1.5))
            Color(0.1, 0.55, 1, 0.95)
            Ellipse(pos=(self.center_x-size/2, self.center_y-size/2), size=(size, size))
            Color(1, 1, 1, 0.9)
            Ellipse(pos=(self.center_x-14, self.center_y+18), size=(28, 28))

class Butler(App):
    def build(self):
        self.data = {'key':'', 'notes':[], 'reminders':[]}
        try: self.data.update(json.load(open(SAVE)))
        except Exception: pass
        self.torch = False
        root = BoxLayout(orientation='vertical', padding=14, spacing=8)
        with root.canvas.before:
            Color(0.01, 0.03, 0.10, 1)
            self.rbg = RoundedRectangle(radius=[0])
        root.bind(pos=lambda *a: setattr(self.rbg,'pos',root.pos),
                  size=lambda *a: setattr(self.rbg,'size',root.size))
        root.add_widget(Label(text='NOVA BUTLER AI', font_size=27, bold=True,
                              color=(0.55,0.85,1,1), size_hint_y=None, height=36))
        root.add_widget(Label(text='by HACKER01 (Dominic Mastiria)', color=(0.8,0.6,1,1),
                              size_hint_y=None, height=22))
        root.add_widget(Orb())
        self.status = Label(text='', color=(0.4,1,0.8,1), size_hint_y=None, height=24)
        root.add_widget(self.status)
        self.key = TextInput(hint_text='Paste Gemini API key here, saved on phone only',
                             password=True, multiline=False, size_hint_y=None, height=44,
                             text=self.data.get('key',''))
        root.add_widget(self.key)
        scroll = ScrollView()
        self.chat = Label(text='Nova: Good day, Boss. Command me.\nTry: open whatsapp / battery / search cats / note buy airtime',
                          halign='left', valign='top', size_hint_y=None, color=(1,1,1,1))
        self.chat.bind(texture_size=lambda *a: setattr(self.chat,'height',self.chat.texture_size[1]+30))
        self.chat.bind(width=lambda *a: setattr(self.chat,'text_size',(self.chat.width,None)))
        scroll.add_widget(self.chat); root.add_widget(scroll)
        grid = GridLayout(cols=4, spacing=6, size_hint_y=None, height=104)
        for name, cmd in [('WhatsApp','open whatsapp'),('YouTube','open youtube'),
                          ('Camera','open camera'),('Torch','torch'),
                          ('Battery','battery'),('Time','time'),
                          ('Notes','show notes'),('Joke','tell me a joke')]:
            b = Button(text=name, background_color=(0.08,0.18,0.38,1), bold=True)
            b.bind(on_press=lambda x, c=cmd: self.handle(c)); grid.add_widget(b)
        root.add_widget(grid)
        row = BoxLayout(spacing=8, size_hint_y=None, height=56)
        self.input = TextInput(hint_text='Ask Nova...', multiline=False)
        self.input.bind(on_text_validate=lambda *a: self.send())
        send = Button(text='SEND', size_hint_x=None, width=92,
                      background_color=(0.45,0.2,1,1), bold=True)
        send.bind(on_press=lambda *a: self.send())
        row.add_widget(self.input); row.add_widget(send); root.add_widget(row)
        Clock.schedule_interval(self.update_status, 3); self.update_status(0)
        return root

    def save(self):
        self.data['key'] = self.key.text.strip()
        try: json.dump(self.data, open(SAVE,'w'))
        except Exception: pass

    def update_status(self, dt):
        self.status.text = f"Battery {battery()}   RAM {ram()}   Storage {storage()}   {time.strftime('%H:%M')}"

    def say(self, who, msg):
        self.chat.text += f"\n\n{who}: {msg}"
        if who == 'Nova' and tts:
            try: tts.speak(msg[:220])
            except Exception: pass

    def send(self):
        msg = self.input.text.strip()
        if not msg: return
        self.input.text = ''; self.handle(msg)

    def handle(self, msg):
        self.say('You', msg); self.save()
        low = msg.lower()
        if 'whatsapp' in low:
            open_app('com.whatsapp','https://wa.me'); self.say('Nova','Opening WhatsApp, Boss.'); return
        if 'youtube' in low:
            open_app('com.google.android.youtube','https://youtube.com'); self.say('Nova','Opening YouTube.'); return
        if 'camera' in low:
            open_app('com.android.camera','https://google.com'); self.say('Nova','Opening Camera.'); return
        if 'torch' in low or 'flashlight' in low:
            self.torch = not self.torch
            try:
                flashlight.on() if self.torch else flashlight.off()
                self.say('Nova','Torch on.' if self.torch else 'Torch off.')
            except Exception: self.say('Nova','Torch failed on this phone.')
            return
        if 'battery' in low:
            self.say('Nova',f'Battery {battery()}, RAM {ram()}, Storage {storage()}.'); return
        if low == 'time' or 'what time' in low:
            self.say('Nova',time.strftime('Time %H:%M, %A %d %B %Y')); return
        if low.startswith('search '):
            q = msg[7:]; webbrowser.open('https://www.google.com/search?q='+urllib.parse.quote(q))
            self.say('Nova','Searching '+q); return
        if low.startswith('call '):
            num = msg[5:].strip(); webbrowser.open('tel:'+num)
            self.say('Nova','Calling '+num); return
        if low.startswith('note '):
            self.data['notes'].append(msg[5:]); self.save(); self.say('Nova','Note saved.'); return
        if 'show notes' in low:
            notes = self.data['notes']
            self.say('Nova','\n'.join(notes) if notes else 'No notes yet.'); return
        if low.startswith('remind '):
            self.data['reminders'].append(msg[7:]); self.save(); self.say('Nova','Reminder saved in list.'); return   
        if 'quote' in low or 'verse' in low:
            self.say('Nova','Discipline beats motivation, Boss. Small steps daily build empires.'); return
        if 'password' in low:
            import random, string
            pw = ''.join(random.choice(string.ascii_letters+string.digits+'!@#$') for _ in range(14))
            self.say('Nova','Strong password: '+pw); return
        if 'coin' in low:
            import random; self.say('Nova','Coin: '+random.choice(['Heads','Tails'])); return
        if 'dice' in low:
            import random; self.say('Nova','Dice: '+str(random.randint(1,6))); return
        if low.startswith('calc '):
            try: self.say('Nova','Answer: '+str(eval(msg[5:], {'__builtins__':{}}, {})))
            except Exception: self.say('Nova','Calc example: calc 250*4+100')
            return
        if low.startswith('usd '):
            try: self.say('Nova',f"{float(msg[4:])} USD is about {float(msg[4:])*27:.2f} ZMW, rate changes daily.")
            except Exception: self.say('Nova','Example: usd 10')
            return
        if 'weather' in low:
            webbrowser.open('https://www.google.com/search?q=weather+Lusaka')
            self.say('Nova','Opening Lusaka weather.'); return
        if 'news' in low:
            webbrowser.open('https://news.google.com')
            self.say('Nova','Opening news.'); return
        if 'pomodoro' in low or 'focus' in low:
            self.say('Nova','Focus mode, Boss: 25 minutes work, phone down, then 5 minutes rest. Start now.'); return
        if 'sos' in low or 'emergency' in low:
            webbrowser.open('tel:911'); self.say('Nova','Opening emergency dialer.'); returnif not self.key.text.strip():
        if not self.key.text.strip():
            self.say('Nova','Boss, paste Gemini API key in top box first.'); return
        self.say('Nova','Thinking...')
        threading.Thread(target=self.ai, args=(msg,), daemon=True).start()

    def ai(self, msg):
        try:
            url = ('https://generativelanguage.googleapis.com/v1beta/models/'
                   'gemini-2.0-flash:generateContent?key=' + self.key.text.strip())
            body = json.dumps({'contents':[{'parts':[{'text':
                'You are Nova Butler AI, supreme personal butler created by HACKER01 '
                '(Dominic Mastiria). Answer short, royal, helpful. User: ' + msg}]}]}).encode()
            req = urllib.request.Request(url, data=body, headers={'Content-Type':'application/json'})
            data = json.load(urllib.request.urlopen(req, timeout=60))
            answer = data['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            answer = f'AI failed: {e}'
        Clock.schedule_once(lambda dt: self.say('Nova', answer))

Butler().run()
