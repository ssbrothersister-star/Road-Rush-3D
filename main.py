from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Triangle, Ellipse, Line
from kivy.core.window import Window
from kivy.metrics import dp
from random import randint, choice
from math import sin

class RacingGame(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.player_x = 0.5
        self.speed = 0.55
        self.distance = 0
        self.score = 0
        self.coins = 0
        self.obstacles = []
        self.coin_items = []
        self.spawn_timer = 0
        self.coin_timer = 0
        self.game_over = False
        self.started = False
        self.left = self.right = False
        self.bind(size=self.draw, pos=self.draw)
        Clock.schedule_interval(self.update, 1/60)

    def road_edges(self, y):
        # Perspective road narrows toward the horizon.
        t = max(0, min(1, y / max(1, self.height)))
        half = self.width * (0.08 + 0.36 * t)
        center = self.width * 0.5 + sin(self.distance * 0.001 + (1-t)*2) * self.width * 0.025 * t
        return center-half, center+half, center

    def draw_car(self, cx, cy, scale, color):
        w, h = self.width*0.075*scale, self.height*0.12*scale
        Color(0,0,0,0.35)
        Ellipse(pos=(cx-w*0.65, cy-h*0.55), size=(w*1.3,h*0.25))
        Color(*color)
        # body
        Triangle(points=[cx-w/2,cy-h/2, cx+w/2,cy-h/2, cx+w*0.38,cy+h/2])
        Triangle(points=[cx-w/2,cy-h/2, cx+w*0.38,cy+h/2, cx-w*0.38,cy+h/2])
        Color(0.08,0.12,0.18,1)
        Triangle(points=[cx-w*0.28,cy, cx+w*0.28,cy, cx+w*0.20,cy+h*0.32])
        Triangle(points=[cx-w*0.28,cy, cx+w*0.20,cy+h*0.32, cx-w*0.20,cy+h*0.32])
        Color(0.05,0.05,0.05,1)
        Rectangle(pos=(cx-w*0.57,cy-h*0.28),size=(w*0.15,h*0.3))
        Rectangle(pos=(cx+w*0.42,cy-h*0.28),size=(w*0.15,h*0.3))
        Color(1,0.9,0.55,1)
        Rectangle(pos=(cx-w*0.32,cy-h*0.45),size=(w*0.18,h*0.07))
        Rectangle(pos=(cx+w*0.14,cy-h*0.45),size=(w*0.18,h*0.07))

    def draw(self, *args):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0: return
        with self.canvas:
            # sky and distant landscape
            Color(0.34,0.68,0.91,1); Rectangle(pos=self.pos,size=self.size)
            Color(0.22,0.58,0.31,1); Rectangle(pos=(0,0),size=(self.width,self.height*0.34))
            # distant sun
            Color(1,0.86,0.45,1); Ellipse(pos=(self.width*.78,self.height*.72),size=(self.width*.12,self.width*.12))
            # road trapezoid
            l0,r0,_ = self.road_edges(self.height*.32)
            l1,r1,_ = self.road_edges(self.height*1.02)
            Color(0.19,0.20,0.22,1)
            Triangle(points=[l0,self.height*.32,r0,self.height*.32,r1,self.height*1.02])
            Triangle(points=[l0,self.height*.32,r1,self.height*1.02,l1,self.height*1.02])
            # road shoulders
            Color(0.92,0.92,0.86,1)
            Line(points=[l0,self.height*.32,l1,self.height*1.02],width=dp(3))
            Line(points=[r0,self.height*.32,r1,self.height*1.02],width=dp(3))
            # dashed lane markers
            for i in range(12):
                y = self.height*.32 + ((i/12 + (self.distance*.0007)%1)*self.height*.68)
                t = (y/self.height)
                _,_,c = self.road_edges(y)
                dash_w = self.width*(.006+.012*t)
                Color(0.95,0.93,0.72,0.9)
                Rectangle(pos=(c-dash_w/2,y),size=(dash_w,self.height*(.012+.02*t)))
            # roadside posts
            for side in (-1,1):
                for i in range(8):
                    y=self.height*.34+((i/8+(self.distance*.00045)%1)*self.height*.65)
                    l,r,c=self.road_edges(y); x=l-self.width*.025 if side<0 else r+self.width*.025
                    s=.35+.75*y/self.height
                    Color(0.95,0.92,0.82,1); Rectangle(pos=(x-dp(2)*s,y),size=(dp(4)*s,dp(22)*s))
            # obstacles
            for ob in self.obstacles:
                y=ob[1]; _,_,c=self.road_edges(y)
                x=c+(ob[0]-.5)*self.width*.66*(y/self.height+.12)
                self.draw_car(x,y,self.max(.35,y/self.height), (0.86,0.18,0.13,1))
            # coins
            for coin in self.coin_items:
                y=coin[1]; _,_,c=self.road_edges(y)
                x=c+(coin[0]-.5)*self.width*.66*(y/self.height+.12)
                s=max(.35,y/self.height)
                Color(1,.78,.05,1); Ellipse(pos=(x-dp(8)*s,y),size=(dp(16)*s,dp(16)*s))
                Color(1,.95,.45,1); Line(circle=(x,y+dp(8)*s,dp(5)*s),width=dp(1.5))
            # player car
            _,_,center=self.road_edges(self.height*.12)
            px=center+(self.player_x-.5)*self.width*.66
            self.draw_car(px,self.height*.10,1.18,(0.08,0.42,0.95,1))
            # HUD
            Color(0.02,0.04,0.08,.72); Rectangle(pos=(dp(8),self.height-dp(58)),size=(self.width-dp(16),dp(48)))
        # labels are managed by parent overlay

    def max(self,a,b): return a if a>b else b

    def update(self, dt):
        if not self.started or self.game_over: return
        self.distance += dt * (450 + self.speed*500)
        self.score += int(dt*10*(1+self.speed))
        move = dt*0.9
        if self.left: self.player_x -= move
        if self.right: self.player_x += move
        self.player_x=max(.12,min(.88,self.player_x))
        self.spawn_timer += dt
        self.coin_timer += dt
        if self.spawn_timer > max(.48,1.25-self.speed*.5):
            self.spawn_timer=0
            self.obstacles.append([choice([.28,.5,.72]), self.height*.92])
        if self.coin_timer > .8:
            self.coin_timer=0
            self.coin_items.append([choice([.28,.5,.72]),self.height*.82])
        for item in self.obstacles: item[1] -= dt*self.height*(.45+self.speed*.42)
        for item in self.coin_items: item[1] -= dt*self.height*(.45+self.speed*.42)
        self.obstacles=[o for o in self.obstacles if o[1]>-self.height*.1]
        self.coin_items=[c for c in self.coin_items if c[1]>-self.height*.1]
        # collision check near the player
        for ob in self.obstacles:
            if ob[1] < self.height*.19 and ob[1] > self.height*.045 and abs(ob[0]-self.player_x)<.17:
                self.game_over=True
        for coin in self.coin_items[:]:
            if coin[1] < self.height*.19 and coin[1] > self.height*.045 and abs(coin[0]-self.player_x)<.16:
                self.coins+=1; self.coin_items.remove(coin)
        self.speed=min(1.0,self.speed+dt*.006)
        self.draw()
        if hasattr(self,'hud'):
            self.hud.text=f"SCORE  {self.score}     COINS  {self.coins}     SPEED  {int(80+self.speed*120)}"
        if self.game_over and hasattr(self,'status'):
            self.status.text=f"CRASH!   Score: {self.score}   Coins: {self.coins}\nTap RESTART to race again"

    def start(self):
        self.started=True; self.game_over=False
        self.player_x=.5; self.speed=.55; self.distance=0; self.score=0; self.coins=0
        self.obstacles=[]; self.coin_items=[]; self.spawn_timer=0; self.coin_timer=0
        if hasattr(self,'status'): self.status.text=""

class RacingApp(App):
    def build(self):
        root=FloatLayout()
        self.game=RacingGame(size_hint=(1,1))
        root.add_widget(self.game)
        self.game.hud=Label(text="SCORE  0     COINS  0     SPEED  190",size_hint=(.9,None),height=dp(40),
                            pos_hint={'x':.05,'top':.985},bold=True,color=(1,1,1,1),font_size='14sp')
        root.add_widget(self.game.hud)
        self.game.status=Label(text="ROAD RUSH 3D\nTap START, steer with ◀ and ▶",
                               size_hint=(.9,None),height=dp(100),pos_hint={'center_x':.5,'center_y':.62},
                               bold=True,color=(1,1,1,1),font_size='20sp',halign='center')
        root.add_widget(self.game.status)
        def control(text, x, callback):
            b=Button(text=text,size_hint=(.22,.11),pos_hint={'x':x,'y':.025},
                     background_color=(.05,.12,.25,.88),font_size='26sp')
            b.bind(on_press=lambda *_: callback(True))
            b.bind(on_release=lambda *_: callback(False))
            root.add_widget(b)
        control("◀",.04,lambda v:setattr(self.game,'left',v))
        control("▶",.74,lambda v:setattr(self.game,'right',v))
        start=Button(text="START / RESTART",size_hint=(.38,.085),pos_hint={'center_x':.5,'y':.04},
                     background_color=(.05,.45,.2,1),font_size='15sp')
        start.bind(on_release=lambda *_: self.begin())
        root.add_widget(start)
        return root
    def begin(self):
        self.game.start()
        self.game.status.text=""
    def on_pause(self): return True

if __name__ == '__main__':
    RacingApp().run()
