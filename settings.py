import pygame

class Settings:
    '''存储该游戏所有设置'''
    def __init__(self):
        self.screen_width = 1200
        self.screen_height = 800
        self.speed = 7.5
        self.walker01speed = 7
        self.bullet_speed = 8.0
        self.walkerbullet_speed = 8.0
        self.bullets_allowed = 5
        self.w_kuromi_speed = 1.0
        self.fullscreen = False
        self.title_image = pygame.image.load("sucai/title.png")
        self.bg_image = pygame.image.load("sucai/background.png")
        self.bg_image2 = pygame.image.load("sucai/background2.png")
        self.bg_image3 = pygame.image.load("sucai/background3.png")
        self.info = pygame.display.Info()
    
    def fullscreenmode(self):
        wcanshu = self.info.current_w/1200
        hcanshu = self.info.current_h/800
        self.screen_width = self.info.current_w
        self.screen_height = self.info.current_h
        self.speed = 7.5 * wcanshu
        self.walker01speed = 7 * wcanshu
        self.bullet_speed = 8.0 * hcanshu
        self.w_kuromi_speed = 1.0 * wcanshu

