from __future__ import annotations

import random
import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox

from .ai import choose_bid, choose_move
from .cards import Card
from .game import Game, Phase


BG = "#0b503f"
TABLE = "#10634c"
PANEL = "#174f42"
GOLD = "#f3c969"
TEXT = "#f7f3e8"
MUTED = "#b9d3ca"
RED = "#c73e3a"
FONT = "Microsoft YaHei UI"


class HandCanvas(tk.Canvas):
    def __init__(self, master: tk.Misc, on_select: Callable[[], None]) -> None:
        super().__init__(
            master,
            height=156,
            bg=TABLE,
            highlightthickness=0,
            cursor="hand2",
        )
        self.cards: list[Card] = []
        self.selected: set[Card] = set()
        self.on_select = on_select
        self._rects: list[tuple[float, float, float, float, Card]] = []
        self.bind("<Configure>", lambda _event: self.redraw())
        self.bind("<Button-1>", self._click)

    def set_cards(self, cards: list[Card]) -> None:
        self.cards = cards
        self.selected.intersection_update(cards)
        self.redraw()

    def set_selected(self, cards: list[Card]) -> None:
        self.selected = set(cards)
        self.redraw()
        self.on_select()

    def clear_selection(self) -> None:
        self.selected.clear()
        self.redraw()

    def selected_cards(self) -> list[Card]:
        return [card for card in self.cards if card in self.selected]

    def redraw(self) -> None:
        self.delete("all")
        self._rects.clear()
        if not self.cards:
            return
        width = max(self.winfo_width(), 760)
        height = max(self.winfo_height(), 156)
        card_width, card_height = 76, 110
        step = min(52, (width - card_width - 48) / max(len(self.cards) - 1, 1))
        total_width = card_width + step * (len(self.cards) - 1)
        start_x = (width - total_width) / 2
        for index, card in enumerate(self.cards):
            x = start_x + index * step
            y = height - card_height - (34 if card in self.selected else 10)
            selected = card in self.selected
            self.create_rectangle(
                x,
                y,
                x + card_width,
                y + card_height,
                fill="#fff4c2" if selected else "#fffdf7",
                outline=GOLD if selected else "#c8c4b8",
                width=3 if selected else 1,
            )
            color = RED if card.is_red else "#202a2a"
            self.create_text(
                x + 9,
                y + 8,
                text=card.rank_name,
                anchor="nw",
                fill=color,
                font=(FONT, 13 if card.rank >= 16 else 18, "bold"),
            )
            self.create_text(
                x + card_width / 2,
                y + 68,
                text=card.suit or "JOKER",
                fill=color,
                font=(FONT, 30 if card.suit else 11, "bold"),
            )
            self._rects.append((x, y, x + card_width, y + card_height, card))

    def _click(self, event: tk.Event) -> None:
        for left, top, right, bottom, card in reversed(self._rects):
            if left <= event.x <= right and top <= event.y <= bottom:
                if card in self.selected:
                    self.selected.remove(card)
                else:
                    self.selected.add(card)
                self.redraw()
                self.on_select()
                return


class DouDiZhuUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("欢乐斗地主 · 单机版")
        self.root.geometry("1180x820")
        self.root.minsize(1000, 740)
        self.root.configure(bg=BG)
        self.rng = random.Random()
        self.game = Game(self.rng)
        self.container: tk.Frame | None = None
        self.generation = 0
        self.actions = ["等待抢地主", "等待抢地主", "等待抢地主"]
        self.show_start()

    def _replace_container(self, bg: str = BG) -> tk.Frame:
        if self.container is not None:
            self.container.destroy()
        self.container = tk.Frame(self.root, bg=bg)
        self.container.pack(fill="both", expand=True)
        return self.container

    def show_start(self) -> None:
        self.generation += 1
        frame = self._replace_container()
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)
        center = tk.Frame(frame, bg=BG)
        center.grid(row=0, column=0)
        tk.Label(
            center,
            text="♠  ♥  ♣  ♦",
            bg=BG,
            fg=GOLD,
            font=(FONT, 26),
        ).pack(pady=(0, 22))
        tk.Label(
            center,
            text="斗 地 主",
            bg=BG,
            fg=TEXT,
            font=(FONT, 62, "bold"),
        ).pack()
        tk.Label(
            center,
            text="经 典 三 人 · 单 机 对 战",
            bg=BG,
            fg=MUTED,
            font=(FONT, 17),
        ).pack(pady=(12, 48))
        self._button(center, "开始游戏", self.start_game, GOLD, "#3e331c", 20).pack(
            ipadx=38, ipady=10
        )
        tk.Label(
            center,
            text="随机发牌  ·  自由抢地主  ·  智能电脑陪玩",
            bg=BG,
            fg=MUTED,
            font=(FONT, 12),
        ).pack(pady=(30, 0))
        tk.Label(
            frame,
            text="无需联网 · 使用 Python Tkinter 构建",
            bg=BG,
            fg="#80aa9b",
            font=(FONT, 10),
        ).place(relx=0.5, rely=0.94, anchor="center")

    def start_game(self) -> None:
        self.generation += 1
        self.game.new_game()
        self.actions = ["等待抢地主"] * 3
        self._build_game_table()
        self.update_view()

    def _build_game_table(self) -> None:
        frame = self._replace_container(TABLE)
        header = tk.Frame(frame, bg=PANEL, height=62)
        header.pack(fill="x")
        header.pack_propagate(False)
        self._button(header, "返回首页", self.show_start, PANEL, TEXT, 11).pack(
            side="left", padx=(22, 8), pady=13
        )
        self._button(header, "重新开局", self.start_game, PANEL, TEXT, 11).pack(
            side="left", padx=8, pady=13
        )
        tk.Label(
            header,
            text="经典斗地主",
            bg=PANEL,
            fg=GOLD,
            font=(FONT, 20, "bold"),
        ).pack(side="left", padx=28)
        self.turn_label = tk.Label(
            header, text="", bg=PANEL, fg=TEXT, font=(FONT, 13, "bold")
        )
        self.turn_label.pack(side="right", padx=28)

        opponents = tk.Frame(frame, bg=TABLE)
        opponents.pack(fill="x", padx=24, pady=(18, 0))
        self.role_labels: list[tk.Label] = [tk.Label(frame) for _ in range(3)]
        self.count_labels: list[tk.Label] = [tk.Label(frame) for _ in range(3)]
        self.action_labels: list[tk.Label] = [tk.Label(frame) for _ in range(3)]
        self._opponent_panel(opponents, 1, "left")
        self._opponent_panel(opponents, 2, "right")

        bottom = tk.Frame(opponents, bg=TABLE)
        bottom.pack(side="top", expand=True)
        tk.Label(
            bottom, text="地主底牌", bg=TABLE, fg=MUTED, font=(FONT, 11)
        ).pack(pady=(0, 7))
        cards_row = tk.Frame(bottom, bg=TABLE)
        cards_row.pack()
        self.bottom_labels: list[tk.Label] = []
        for _ in range(3):
            label = tk.Label(
                cards_row,
                text="底牌",
                width=7,
                height=3,
                bg="#174f42",
                fg=GOLD,
                relief="ridge",
                bd=2,
                font=(FONT, 12, "bold"),
            )
            label.pack(side="left", padx=4)
            self.bottom_labels.append(label)

        center = tk.Frame(frame, bg=TABLE)
        center.pack(fill="both", expand=True, padx=100, pady=8)
        self.center_label = tk.Label(
            center,
            text="",
            bg=TABLE,
            fg=TEXT,
            font=(FONT, 16, "bold"),
            wraplength=740,
            justify="center",
        )
        self.center_label.pack(expand=True)

        player_bar = tk.Frame(frame, bg=TABLE)
        player_bar.pack(fill="x", padx=28)
        self._replace_role_label(0, player_bar, "left")
        self._replace_count_label(0, player_bar, "left")
        self._replace_action_label(0, player_bar, "right")

        self.hand_view = HandCanvas(frame, self._selection_changed)
        self.hand_view.pack(fill="x", padx=18)
        self.message_label = tk.Label(
            frame, text="点击手牌将其提起，再点击“出牌”", bg=TABLE, fg=MUTED, font=(FONT, 11)
        )
        self.message_label.pack(pady=(0, 5))

        self.controls = tk.Frame(frame, bg=TABLE)
        self.controls.pack(fill="x", pady=(0, 16))
        self.bid_controls = tk.Frame(self.controls, bg=TABLE)
        self._button(self.bid_controls, "不抢", lambda: self.human_bid(False), PANEL, TEXT).pack(
            side="left", padx=10
        )
        self._button(self.bid_controls, "抢地主", lambda: self.human_bid(True), GOLD, "#3e331c").pack(
            side="left", padx=10
        )
        self.play_controls = tk.Frame(self.controls, bg=TABLE)
        self._button(self.play_controls, "提示", self.hint, PANEL, TEXT).pack(side="left", padx=8)
        self.pass_button = self._button(self.play_controls, "不出", self.human_pass, PANEL, TEXT)
        self.pass_button.pack(side="left", padx=8)
        self._button(self.play_controls, "出牌", self.human_play, GOLD, "#3e331c").pack(
            side="left", padx=8
        )
        self.again_controls = tk.Frame(self.controls, bg=TABLE)
        self._button(self.again_controls, "再来一局", self.start_game, GOLD, "#3e331c").pack()

    def _opponent_panel(self, parent: tk.Frame, index: int, side: str) -> None:
        panel = tk.Frame(parent, bg=PANEL, padx=18, pady=10)
        panel.pack(side=side)
        name_row = tk.Frame(panel, bg=PANEL)
        name_row.pack(fill="x")
        tk.Label(
            name_row,
            text=self.game.players[index].name,
            bg=PANEL,
            fg=TEXT,
            font=(FONT, 13, "bold"),
        ).pack(side="left")
        self._replace_role_label(index, name_row, "right", padx=(12, 0))
        self._replace_count_label(index, panel, "left", pady=(8, 0))
        self._replace_action_label(index, panel, "left", pady=(4, 0))

    def _replace_role_label(
        self, index: int, parent: tk.Frame, side: str, **pack_options: object
    ) -> None:
        old = self.role_labels[index]
        self.role_labels[index] = tk.Label(
            parent, text="农民", bg=PANEL, fg=MUTED, font=(FONT, 10, "bold"), padx=6
        )
        self.role_labels[index].pack(side=side, **pack_options)
        old.destroy()

    def _replace_count_label(
        self, index: int, parent: tk.Frame, side: str, **pack_options: object
    ) -> None:
        old = self.count_labels[index]
        self.count_labels[index] = tk.Label(parent, bg=PANEL, fg=TEXT, font=(FONT, 12))
        self.count_labels[index].pack(side=side, **pack_options)
        old.destroy()

    def _replace_action_label(
        self, index: int, parent: tk.Frame, side: str, **pack_options: object
    ) -> None:
        old = self.action_labels[index]
        self.action_labels[index] = tk.Label(
            parent, bg=PANEL, fg=GOLD, font=(FONT, 11), wraplength=300
        )
        self.action_labels[index].pack(side=side, **pack_options)
        old.destroy()

    @staticmethod
    def _button(
        parent: tk.Misc,
        text: str,
        command: Callable[[], None],
        bg: str,
        fg: str,
        font_size: int = 13,
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground="#e1b34f" if bg == GOLD else "#246858",
            activeforeground=fg,
            disabledforeground="#78958a",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=(FONT, font_size, "bold"),
            padx=18,
            pady=8,
        )

    def update_view(self) -> None:
        phase = self.game.phase
        self.hand_view.set_cards(self.game.players[0].hand)
        for index, player in enumerate(self.game.players):
            self.role_labels[index].config(
                text="地主" if player.is_landlord else "农民",
                fg=GOLD if player.is_landlord else MUTED,
            )
            self.count_labels[index].config(text=f"剩余 {len(player.hand)} 张手牌")
            self.action_labels[index].config(text=self.actions[index])

        for index, label in enumerate(self.bottom_labels):
            if phase in (Phase.PLAYING, Phase.GAME_OVER):
                card = self.game.bottom_cards[index]
                label.config(text=card.label, bg="#fffdf7", fg=RED if card.is_red else "#202a2a")
            else:
                label.config(text="底牌", bg=PANEL, fg=GOLD)

        self.bid_controls.pack_forget()
        self.play_controls.pack_forget()
        self.again_controls.pack_forget()
        if phase is Phase.BIDDING:
            current = self.game.players[self.game.current_player].name
            self.turn_label.config(text="抢地主阶段")
            self.center_label.config(
                text="轮到你，是否抢地主？" if self.game.current_player == 0 else f"等待 {current} 决策…"
            )
            if self.game.current_player == 0:
                self.bid_controls.pack()
        elif phase is Phase.PLAYING:
            current = self.game.players[self.game.current_player].name
            self.turn_label.config(text=f"当前回合：{current}")
            if self.game.last_move:
                move = self.game.last_move
                cards = "  ".join(card.label for card in move.cards)
                self.center_label.config(text=f"{move.name}\n{cards}")
            else:
                self.center_label.config(text="新一轮 · 自由出牌")
            if self.game.current_player == 0:
                self.play_controls.pack()
                self.pass_button.config(
                    state="normal" if self.game.last_move is not None else "disabled"
                )
        elif phase is Phase.GAME_OVER:
            self.turn_label.config(text="本局结束")
            self.center_label.config(text=self.game.winner_text, fg=GOLD, font=(FONT, 22, "bold"))
            self.again_controls.pack()

    def human_bid(self, bid: bool) -> None:
        if self.game.phase is not Phase.BIDDING or self.game.current_player != 0:
            return
        self.actions[0] = "抢地主" if bid else "不抢"
        result = self.game.submit_bid(0, bid)
        if result == "redeal":
            self.actions = ["等待抢地主"] * 3
            self.message_label.config(text="三位玩家都不抢，已重新洗牌发牌", fg=GOLD)
        else:
            self.message_label.config(text="等待其他玩家决策…", fg=MUTED)
        self.update_view()
        self._schedule_ai()

    def human_play(self) -> None:
        if self.game.phase is not Phase.PLAYING or self.game.current_player != 0:
            return
        cards = self.hand_view.selected_cards()
        if not cards:
            self.message_label.config(text="请先选择要出的牌", fg=GOLD)
            return
        try:
            move = self.game.play_cards(0, cards)
        except ValueError as error:
            self.message_label.config(text=str(error), fg="#ffd0a6")
            return
        self.actions[0] = f"{move.name} · {self._cards_text(move.cards)}"
        self.hand_view.clear_selection()
        self.message_label.config(text="出牌成功", fg=MUTED)
        self._after_action()

    def human_pass(self) -> None:
        if self.game.phase is not Phase.PLAYING or self.game.current_player != 0:
            return
        try:
            self.game.pass_turn(0)
        except ValueError as error:
            self.message_label.config(text=str(error), fg="#ffd0a6")
            return
        self.actions[0] = "不出"
        self.hand_view.clear_selection()
        self._after_action()

    def hint(self) -> None:
        if self.game.phase is not Phase.PLAYING or self.game.current_player != 0:
            return
        choice = choose_move(self.game.players[0].hand, self.game.last_move)
        if choice is None:
            self.message_label.config(text="没有能压过上家的牌，可以选择“不出”", fg=GOLD)
            return
        self.hand_view.set_selected(choice)
        self.message_label.config(text="已为你选中一组可出的牌", fg=MUTED)

    def _ai_turn(self) -> None:
        index = self.game.current_player
        if index == 0:
            return
        if self.game.phase is Phase.BIDDING:
            bid = choose_bid(self.game.players[index].hand, self.rng)
            self.actions[index] = "抢地主" if bid else "不抢"
            result = self.game.submit_bid(index, bid)
            if result == "redeal":
                self.actions = ["等待抢地主"] * 3
                self.message_label.config(text="三位玩家都不抢，已重新洗牌发牌", fg=GOLD)
            self.update_view()
            self._schedule_ai()
            return
        if self.game.phase is not Phase.PLAYING:
            return

        choice = choose_move(self.game.players[index].hand, self.game.last_move)
        if choice is None:
            self.game.pass_turn(index)
            self.actions[index] = "不出"
        else:
            move = self.game.play_cards(index, choice)
            self.actions[index] = f"{move.name} · {self._cards_text(move.cards)}"
        self._after_action()

    def _after_action(self) -> None:
        self.update_view()
        if self.game.phase is Phase.GAME_OVER:
            self._later(self._show_result, 450)
        else:
            self._schedule_ai()

    def _schedule_ai(self) -> None:
        if self.game.phase in (Phase.BIDDING, Phase.PLAYING) and self.game.current_player != 0:
            self._later(self._ai_turn, 700)

    def _later(self, callback: Callable[[], None], delay: int) -> None:
        token = self.generation
        self.root.after(delay, lambda: self._run_scheduled(token, callback))

    def _run_scheduled(self, token: int, callback: Callable[[], None]) -> None:
        if token == self.generation:
            callback()

    def _show_result(self) -> None:
        if self.game.phase is Phase.GAME_OVER:
            messagebox.showinfo("本局结束", self.game.winner_text, parent=self.root)

    def _selection_changed(self) -> None:
        if self.hand_view.selected:
            self.message_label.config(
                text=f"已选择 {len(self.hand_view.selected)} 张牌", fg=MUTED
            )

    @staticmethod
    def _cards_text(cards: tuple[Card, ...]) -> str:
        return " ".join(card.label for card in cards)


def main() -> None:
    root = tk.Tk()
    DouDiZhuUI(root)
    root.mainloop()
