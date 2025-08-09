import sys
'''用于调用退出游戏的功能'''

import pygame
'''包含开发游戏所需的功能'''

from settings import Settings

from arin_character import Arin

import os

from bullet import Bullet

from w_kuromi import W_kuromi

from walker01 import Walker01

from walkerbullet import Walkerbullet

from walkerhp import Walkerhp

from texiao import Texiao

from dialogueBox import DialogueBox

import random

import time

class Savearin:
    '''控制游戏资源和行为'''
    
    def __init__(self):
        pygame.init()
        '''初始化pygame库'''
        self.clock = pygame.time.Clock()
        '''创建时钟实例，用于使用其中的计时方法。'''
        self.settings = Settings()
        self.settings.fullscreen = False
        if self.settings.fullscreen:
            info = pygame.display.Info()
            self.screen = pygame.display.set_mode(
                (info.current_w, info.current_h),
                pygame.FULLSCREEN | pygame.SCALED
            )
            self.settings.fullscreenmode()
            self._fangda()
        else:
            self.screen = pygame.display.set_mode((self.settings.screen_width,self.settings.screen_height))
            '''代表游戏窗口分辨率的元组'''
        pygame.display.set_caption("Save Arin")
        '''窗口标题'''
        self.arin_sprite = Arin(self)  # 创建 Arin 实例
        self.arin = pygame.sprite.GroupSingle(self.arin_sprite)
        self.walker01_sprite = Walker01(self)
        self.walker01 = pygame.sprite.GroupSingle(self.walker01_sprite)
        self.bullets = pygame.sprite.Group()
        '''表示子弹的类'''
        self.w_kuromis = pygame.sprite.Group()
        '''w库洛米'''
        self.walkerhp = Walkerhp(self)
        self._w_kuromicreate()
        '''批量生产w库洛米'''
        self.walkerbullets = pygame.sprite.Group()
        '''表示walker子弹的类'''
        self.texiao = Texiao(self)
        self.font = pygame.font.SysFont("simhei", 28)
        self.mid_dialogue_shown = False
        self.timer_duration_ms = 60_000  # 60s
        self.timer_start_ms = None  # 等开场对白结束后再赋值
        self.time_left_ms = self.timer_duration_ms
        

    def run_game(self):
        self.dialogue = DialogueBox(self.screen, self.font)
        self.dialogue.run_by_tag("opening")
        self.timer_start_ms = pygame.time.get_ticks()
        '''游戏主循环'''
        while True:
            self._check_events()
            '''调用监听辅助方法。'''
            self._update_timer()
            self._update_walkerhp()
            self.arin_sprite.update()
            self.walker01_sprite.update()
            self._update_bullets()
            self._update_walkerbullets()
            self._update_w_kuromis()
            '''print(len(self.bullets))'''
            '''监听子弹数'''
            self._update_screen()
            self.clock.tick(60)
            '''每次循环后检测，如果时间低于这个设定值（1/60秒）则暂停运算，使帧率控制在最高60帧。
            tick的返回值（上次调用以来经过的毫秒数也可以用于速度等计算)。他检测的是两次tick中的间隔时间。
            tick（）应该放在循环末尾，无论其是否被打包进了辅助方法。'''
            if len(self.w_kuromis) ==0 and len(self.walker01) == 0:
                self.timer_start_ms = None
                self.dialogue.number = 1
                self.dialogue.run_by_tag("win")
                self._show_win_screen()
            elif len(self.arin) == 0 or self.time_left_ms == 0:
                self.timer_start_ms = None
                self.dialogue.number = 2
                self.dialogue.run_by_tag("lose")
                self._show_lose_screen()

            
    def _check_events(self):
        '''将事件打包至此（重构）。此循环通常只在类中调用，不会在类外调用，所以作为辅助方法。
        该方法通常是不常修改的，用于维持基本运行的代码。这类方法的名字通常以_打头，import时不会调用。
        另外，类中的方法是同步存在的，所以上方的run_game可以调用这个方法,不过别忘了self.'''
        for event in pygame.event.get():
            '''监听用户操作，event是由event.get返回的列表。'''
            if event.type == pygame.QUIT:
                sys.exit()
                '''退出操作'''
            elif event.type == pygame.KEYDOWN:
                '''检测用户是否按下某个键'''
                self._keydown_event(event)
                '''使用辅助方法时，需要把event传参'''
                    
            elif event.type == pygame.KEYUP:
                '''检测是否某个按下的键松开'''
                self._keyup_event(event)
                    

    '''def _title_screen(self):
        self.screen.blit(self.settings.title_image, (0, 0))
        pygame.display.flip()'''


    def _update_screen(self):
        '''管理刷新屏幕的辅助方法'''
        self.screen.blit(self.settings.bg_image, (0, 0))
        '''从0,0（左上角）开始绘制图片'''
        self.arin.draw(self.screen)
        self.walker01.draw(self.screen)
        self.bullets.draw(self.screen)
        self.w_kuromis.draw(self.screen)
        self.walkerbullets.draw(self.screen)
        self._update_walkerhp()
        self.texiao.hit(self)
        self.texiao.guardupdate(self)
        self.texiao.walkerskills1(self)
        time_text = self._format_mmss(self.time_left_ms if self.timer_start_ms else self.timer_duration_ms)
        surf = self.font.render(time_text, True, (255, 255, 255))
        # 简单描边/阴影，提升可读性（可选）
        shadow = self.font.render(time_text, True, (0, 0, 0))
        tr_x = self.settings.screen_width - 15
        tr_y = 10
        shadow_rect = shadow.get_rect(topright=(tr_x + 1, tr_y + 1))
        text_rect = surf.get_rect(topright=(tr_x, tr_y))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(surf, text_rect)
        pygame.display.flip()
        '''刷新画面（整个画面）'''
        
    
    def _keydown_event(self,event):
        '''需要加上event传参，因为函数作用域内无法读取外部变量。'''
        if event.key == pygame.K_RIGHT:
            '''按下右键时'''
            self.arin_sprite.migi_iku = True
            '''将右移状态激活'''
        elif event.key == pygame.K_LEFT:
            '''按下左键时'''
            '''左右方向的 KEYDOWN 事件不是一次性触发，而是两次独立的事件，
            所以无论用if和elif，在同时按下时两者都会同时激活并被抵消。'''
            self.arin_sprite.hidari_iku = True
            '''将左移状态激活'''
        elif event.key == pygame.K_SPACE:
            self._hassha()
        elif event.key == pygame.K_ESCAPE: 
            self._exit_game()
            

    def _keyup_event(self,event):
        if event.key == pygame.K_RIGHT:
            '''松开的是右键'''
            self.arin_sprite.migi_iku = False
            self.arin_sprite.migicount = 0
            '''将右移状态关闭'''
        elif event.key == pygame.K_LEFT:
            '''松开的是左键'''
            self.arin_sprite.hidari_iku = False
            self.arin_sprite.hidaricount = 0
            '''将左移状态关闭'''

    def _update_bullets(self):
        self.bullets.update()
        collisions = pygame.sprite.groupcollide(self.bullets, self.w_kuromis, True, True)
        if collisions:
            self.texiao.kuromihitcount = 20
            first_enemy = next(iter(collisions.values()))[0]  # 获取第一个子弹命中的第一个敌人
            '''collisions（通过pygame.sprite.groupcollide）储存的是两者碰撞后消灭的键值对，键为子弹，值为被击中敌人的列表，键只有一个值，
            列表为多个值。子弹作为键是因为假设一颗子弹消灭多个敌人的情况，如果反过来，则可以把敌人写在前面。values是获取其中所有值。
            next tier则是用于获取可迭代对象中的第一个值，这里的collisions.values()是“列表的列表，此处敌人只有一个列表，故取唯一的值。
            后面的0则是这个列表中的第一个相，这时就是在此刻真正有意义的第一个敌人了，他是所属类的所有属性的集合，也包括rect。topleft则代表
            坐标左上角的点。
            不过需要注意的是，collisions每帧都会变化，如果一个子弹先后击败两个敌人，这两个敌人并不会同时存在于其中，包含多个敌人时是在一帧中
            同时击中多个敌人。'''
            x, y = first_enemy.rect.topleft
            self.texiao.kx = x
            self.texiao.ky = y

        collisions2 = pygame.sprite.groupcollide(self.bullets, self.walker01, True, False)
        if collisions2:
            '''collisions2的值在每一帧都会刷新，因此只有击中的那一帧if collisions2为真。'''
            if self.walker01_sprite.guard == True:
                if random.randint(0, 4) == 1:
                    self.walker01_sprite.hp -= 1
                    self.texiao.hitcount = 20
                    self.texiao.guardcount = 0
                else:
                    self.texiao.guardcount = 20
                    self.texiao.hitcount = 0

            else:
                self.walker01_sprite.hp -= 1
                self.texiao.hitcount = 20
                if self.walker01_sprite.hp == 5:
                    if not self.mid_dialogue_shown:
                        self.mid_dialogue_shown = True
                        self.dialogue.run_by_tag("mid",use_background=False)
                    self.walker01_sprite.skill_group01(self)
                    self.texiao.skills1 = 1

        if self.walker01_sprite.hp == 0:
            self.walker01_sprite.kill()


    def _hassha(self):
        '''创建新子弹并加入bullets group'''
        if len(self.bullets)<self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_walkerbullets(self):
        if len(self.walkerbullets)<self.settings.bullets_allowed and 1 == random.randint(1,30) and len(self.walker01) == 1:
            new_walkerbullet = Walkerbullet(self)
            self.walkerbullets.add(new_walkerbullet)
        self.walkerbullets.update()
        collisions = pygame.sprite.groupcollide(self.walkerbullets,self.arin,True,True)
        
    def _w_kuromicreate(self):
        '''自动召唤库洛米w'''
        w_kuromi = W_kuromi(self)
        w_kuromi_width = w_kuromi.rect.width
        w_kuromi_height = w_kuromi.rect.height
        '''轻微的性能优化，避免每次读取，同时避免在重构函数中增加参数'''
        current_x = w_kuromi_width
        current_y = w_kuromi_height
        y = 0
        while y<3:
            while current_x < (self.settings.screen_width - 2* w_kuromi_width):
                '''最后一个单位的x坐标，小于三倍图像宽度，即和屏幕边缘空两格'''
                self._create_singlewkuromi(current_x,current_y)
                current_x+=w_kuromi_width*2
                '''下一个x坐标'''
            current_x = w_kuromi_width
            current_y += w_kuromi_height*2
            y+=1

    def _create_singlewkuromi(self,sin_current_x,sin_current_y):
        new_w_kuromi = W_kuromi(self)
        '''创建实例'''
        new_w_kuromi.x =  sin_current_x
        '''将此时的x坐标（动态）给新生成实例'''
        new_w_kuromi.sakuhyou = sin_current_x
        new_w_kuromi.soutaisakuhyou = sin_current_x
        new_w_kuromi.rect.x = new_w_kuromi.x
        '''多一次赋值是为了将浮点值变得可读，而计算过程使用浮点值则是为了精度'''
        new_w_kuromi.y =  sin_current_y
        '''将此时的y坐标（动态）给新生成实例'''
        new_w_kuromi.rect.y = new_w_kuromi.y+100
        '''多一次赋值是为了将浮点值变得可读，而计算过程使用浮点值则是为了精度,整体下移'''
        self.w_kuromis.add(new_w_kuromi)
        '''加入group'''

    def _update_w_kuromis(self):
        self.w_kuromis.update()

    def _update_walkerhp(self):
        self.walkerhp.hp = 50*self.walker01_sprite.hp
        self.walkerhp.update()

    def _show_win_screen(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    sys.exit()
            self.clock.tick(60)
            self.screen.blit(self.settings.bg_image2, (0, 0))
            pygame.display.flip()
            self.clock.tick(60)

    def _show_lose_screen(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    sys.exit()

            self.clock.tick(60)
            self.screen.blit(self.settings.bg_image3, (0, 0))
            pygame.display.flip()
            self.clock.tick(60)

    def _fangda(self):
        self.settings.bg_image = pygame.transform.scale(
        pygame.image.load("sucai/background.png").convert(),
        (self.settings.screen_width, self.settings.screen_height)
    )
        self.settings.bg_image2 = pygame.transform.scale(
        pygame.image.load("sucai/background2.png").convert(),
        (self.settings.screen_width, self.settings.screen_height)
    )
        self.settings.bg_image3 = pygame.transform.scale(
        pygame.image.load("sucai/background3.png").convert(),
        (self.settings.screen_width, self.settings.screen_height)
    )
        self.settings.title_image = pygame.transform.scale(
        pygame.image.load("sucai/title.png").convert(),
        (self.settings.screen_width, self.settings.screen_height)
        )

    def _update_timer(self):
        """简单版倒计时（无暂停功能）"""
        if self.timer_start_ms is None:
            return
        now = pygame.time.get_ticks()
        elapsed = now - self.timer_start_ms
        remaining = self.timer_duration_ms - elapsed
        self.time_left_ms = max(0, remaining)

    def _format_mmss(self, ms: int) -> str:
        '''用于显示时间'''
        total_seconds = ms // 1000
        m = total_seconds // 60
        s = total_seconds % 60
        return f"{m:02d}:{s:02d}"

    def _exit_game(self):
        print("[DEBUG] 开始退出流程")
        sys.exit()

if __name__ == '__main__':
    '''只有直接运行时才执行这里的代码'''
    ai = Savearin()
    ai.run_game()