import pygame
import time

class DialogueBox:
    def __init__(self, screen, font, width=1200, height=800):
        self.screen = screen
        self.font = font
        self.screen_width = width
        self.screen_height = height
        self.line_spacing = 5
        '''行间距'''

        # 屏幕尺寸配置
        self.screen_width = width
        self.screen_height = height

        # 对话框区域
        self.box_rect = pygame.Rect(50, self.screen_height - 200, self.screen_width - 100, 180)
        self.avatar_rect = pygame.Rect(60, self.screen_height - 190, 120, 120)
        self.text_rect = pygame.Rect(200, self.screen_height - 180, self.screen_width - 250, 140)

        # 状态控制
        self.number = 0
        self.char_index = 0
        self.typing = True
        self._avatar_cache = {}
        '''头像缓存'''
        self.last_update = pygame.time.get_ticks()
        self.char_delay = 40  # ms
        self.clock = pygame.time.Clock()

        self.dialogue_table = {
            "opening":[
            {"name": "艾琳", "text": "混蛋...（空格键继续）", "avatar": "sucai/arinavatar.png"},
            {"name": "走路人", "text": "别挣扎了...哦，要不我们来玩个游戏？", "avatar": "sucai/walkeravatar.png"},
            {"name": "艾琳", "text": "游戏？", "avatar": "sucai/arinavatar.png"},
            {"name": "走路人", "text": "我给你松绑，60秒之内如果你能打败我，就放你出去，不过你要是输给我的话...", "avatar": "sucai/walkeravatar.png"},
            {"name": "艾琳", "text": "...", "avatar": "sucai/arinavatar.png"},
            {"name": "走路人", "text": "你懂的，嘿嘿嘿。", "avatar": "sucai/walkeravatar.png"},
            {"name": "艾琳", "text": "...放马过来。", "avatar": "sucai/arinavatar.png"},
            {"name": "走路人", "text": "啊对了，听说你喜欢库洛米？这些是库洛米丶大人给你准备的礼物喔！", "avatar": "sucai/walkeravatar.png"}
            ],
            "mid":[
            {"name": "走路人", "text": "可，可恶！金钱盾！极速暗器！。", "avatar": "sucai/walkeravatar.png"}
            ],
            "lose":[
            {"name": "艾琳", "text": "你，你耍赖！那么多库洛米！", "avatar": "sucai/arinavatar.png"},
            {"name": "走路人", "text": "怎么，那也是我实力的一部分，好了，那么接下来...", "avatar": "sucai/walkeravatar.png"},
            {"name": "艾琳", "text": "可恶...", "avatar": "sucai/arinavatar.png"},
            ],
            "win":[
            {"name": "走路人", "text": "这，这不可能...饶命啊！我，我放你走!", "avatar": "sucai/walkeravatar.png"},
            {"name": "艾琳", "text": "放我走？是不是还没搞清楚立场，是谁放谁？看样子要好好惩罚一下你才行。", "avatar": "sucai/arinavatar.png"},
            {"name": "走路人", "text": "惩罚...？", "avatar": "sucai/walkeravatar.png"},
            {"name": "艾琳", "text": "还不张嘴?", "avatar": "sucai/arinavatar.png"},
            ]

}
        self.title_image = pygame.image.load("sucai/title.png")
        self.win_image = pygame.image.load("sucai/win1.png")
        self.lose_image = pygame.image.load("sucai/lose1.png")

    def load_dialogue(self, dialogue_list):
        self.dialogue_data = dialogue_list

    def run(self, use_background=True):
        i = 0
        self.char_index = 0
        self.typing = True
        self.last_update = pygame.time.get_ticks()

        # 可选：关闭按键自动连发（或用下面的 repeat 判断）
        try:
            pygame.key.set_repeat(0)
        except Exception:
            pass

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit();
                    exit()

                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    # 忽略长按触发的重复KEYDOWN（pygame2支持event.repeat）
                    if hasattr(event, "repeat") and event.repeat:
                        continue

                    if self.typing:
                        # —— 快进本句：直接显示到结尾 ——
                        # 若首帧还没wrap好，等_draw_frame会处理；此处做防御
                        total = sum(len(line) for line in getattr(self, "_wrapped_lines", [])) if hasattr(self,
                                                                                                          "_wrapped_lines") else None
                        if total is not None and total > 0:
                            self.char_index = total
                            self.typing = False
                        else:
                            # 没有_wrap信息时，先标记，_draw_frame首帧会把typing置False
                            self._fast_forward_pending = True
                    else:
                        # —— 下一句 ——
                        i += 1
                        self.char_index = 0
                        self.typing = True
                        self._current_entry_text = None  # 强制下一帧重新wrap

            # ✅ 安全退出：防止访问越界
            if i >= len(self.dialogue_data):
                return  # 安全返回主程序

            if use_background:
                if self.number == 0:
                    self.screen.blit(self.title_image, (0, 0))
                elif self.number == 1:
                        self.screen.blit(self.win_image, (0, 0))
                elif self.number == 2:
                        self.screen.blit(self.lose_image, (0, 0))
            self._draw_frame(self.dialogue_data[i])
            pygame.display.flip()
            self.clock.tick(60)

    def _draw_frame(self, entry):
        pygame.draw.rect(self.screen, (30, 30, 30), self.box_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), self.box_rect, 3)

        # 绘制头像
        avatar_img = self._get_avatar(entry["avatar"])
        avatar_img = pygame.transform.scale(avatar_img, (self.avatar_rect.w, self.avatar_rect.h))
        self.screen.blit(avatar_img, self.avatar_rect.topleft)

        # ✅ 新增：绘制角色名字（在头像下方居中）
        name = entry.get("name", "")
        if name:
            name_surface = self.font.render(name, True, (255, 255, 255))
            name_x = self.avatar_rect.centerx - name_surface.get_width() // 2
            name_y = self.avatar_rect.bottom + 5
            self.screen.blit(name_surface, (name_x, name_y))

        # 打字效果处理
        full_text = entry["text"]
        now = pygame.time.get_ticks()

        # 当切换到新句子时，预先做“固定换行”，避免重排
        if getattr(self, "_current_entry_text", None) != full_text:
            self._current_entry_text = full_text
            self._wrapped_lines = self._wrap_text_fixed(full_text)  # 稳定换行（逐字）
            self.char_index = 0
            self.typing = True
            self.last_update = now

        # 递增打字
        if self.typing and now - self.last_update > self.char_delay:
            self.char_index += 1
            self.last_update = now
            total_chars = sum(len(line) for line in self._wrapped_lines)
            if self.char_index >= total_chars:
                self.char_index = total_chars
                self.typing = False

            # 按固定行逐字渲染
        self._render_text_progress(self._wrapped_lines, self.char_index)

    def _wrap_text_fixed(self, text):
        """
        按像素宽度逐字换行（兼容中文/无空格文本），返回 [line_str, ...]，不含换行符。
        支持手动换行符 '\n'：遇到即强制断行。
        """
        max_w = self.text_rect.width
        lines = []
        cur = ""

        for ch in text:
            if ch == '\n':
                lines.append(cur)
                cur = ""
                continue

            # 尝试把 ch 放进当前行
            w, _ = self.font.size(cur + ch)
            if w <= max_w:
                cur += ch
            else:
                # 当前行已满，换到下一行
                lines.append(cur)
                cur = ch

        # 尾行
        lines.append(cur)
        return lines

    def _render_text_progress(self, lines, visible_chars):
        """
        在固定换行的基础上，按“已露出字符数”逐行渲染，避免行重排。
        超出高度则截断并在末行尾部加“…”
        """
        line_h = self.font.get_linesize() + self.line_spacing
        max_lines = max(1, self.text_rect.height // line_h)

        y = self.text_rect.top
        chars_left = visible_chars

        for i, line in enumerate(lines[:max_lines]):
            # 决定本行要显示的字符数
            if chars_left >= len(line):
                show = line
                chars_left -= len(line)
            else:
                show = line[:max(0, chars_left)]
                chars_left = 0

            rendered = self.font.render(show, True, (255, 255, 255))
            self.screen.blit(rendered, (self.text_rect.left, y))
            y += line_h

            if chars_left == 0:
                # 还在打字阶段 / 或本句已显示完
                break

        # 若文本被高度截断且还有未显示的内容，给个省略提示
        total_chars = sum(len(l) for l in lines)
        if visible_chars < total_chars:
            # 正在打字：可不加省略号
            pass
        else:
            # 全部显示完但被高度裁剪了
            if len(lines) > max_lines:
                ell = self.font.render("…", True, (255, 255, 255))
                last_y = self.text_rect.top + (max_lines - 1) * line_h
                # 画在最后一行尾部
                lx = self.text_rect.left + self.font.size(lines[max_lines - 1])[0]
                self.screen.blit(ell, (lx, last_y))

    def run_by_tag(self, tag, use_background=True):
        if tag not in self.dialogue_table:
            print(f"[ERROR] 未找到对话标签：{tag}")
            return

        self.load_dialogue(self.dialogue_table[tag])
        self.run(use_background=use_background)

    def _get_avatar(self, path):
        if path not in self._avatar_cache:
            img = pygame.image.load(path).convert_alpha()
            self._avatar_cache[path] = img
        return self._avatar_cache[path]