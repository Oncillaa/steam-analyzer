# -*- coding: utf-8 -*-
import requests
import json
from datetime import datetime
import webbrowser
import os
from collections import Counter
import tkinter as tk
from tkinter import messagebox

game_details_cache = {}

def get_json(url):
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            return resp.json()
    except:
        pass
    return {}

def get_player_info(api_key, steam_id):
    url = f"http://api.steampowered.com/ISteamUser/GetPlayerSummaries/v0002/?key={api_key}&steamids={steam_id}"
    data = get_json(url)
    players = data.get('response', {}).get('players', [])
    return players[0] if players else {}

def get_player_level(api_key, steam_id):
    url = f"http://api.steampowered.com/IPlayerService/GetSteamLevel/v1/?key={api_key}&steamid={steam_id}"
    return get_json(url).get('response', {}).get('player_level', 0)

def get_owned_games(api_key, steam_id):
    url = f"http://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/?key={api_key}&steamid={steam_id}&format=json&include_appinfo=1"
    return get_json(url).get('response', {}).get('games', [])

def get_recent_games(api_key, steam_id):
    url = f"http://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v0001/?key={api_key}&steamid={steam_id}"
    return get_json(url).get('response', {}).get('games', [])

def get_achievements(api_key, steam_id, appid):
    url = f"http://api.steampowered.com/ISteamUserStats/GetPlayerAchievements/v0001/?appid={appid}&key={api_key}&steamid={steam_id}"
    data = get_json(url)
    achievements = data.get('playerstats', {}).get('achievements', [])
    total = len(achievements)
    unlocked = sum(1 for a in achievements if a.get('achieved') == 1)
    return total, unlocked

def get_badges(api_key, steam_id):
    url = f"http://api.steampowered.com/IPlayerService/GetBadges/v1/?key={api_key}&steamid={steam_id}"
    return get_json(url).get('response', {}).get('badges', [])

def get_friends_count(api_key, steam_id):
    url = f"http://api.steampowered.com/ISteamUser/GetFriendList/v0001/?key={api_key}&steamid={steam_id}"
    return len(get_json(url).get('friendslist', {}).get('friends', []))

def get_game_details(appid):
    if appid in game_details_cache:
        return game_details_cache[appid]
    
    url = f"https://store.steampowered.com/api/appdetails?appids={appid}&cc=ru&l=russian"
    data = get_json(url)
    
    result = {'genres': [], 'price_rub': 0, 'price_display': ''}
    
    try:
        app_data = data.get(str(appid), {})
        if app_data.get('success'):
            details = app_data['data']
            result['genres'] = [g['description'] for g in details.get('genres', [])]
            
            price_info = details.get('price_overview', {})
            if price_info:
                final = price_info.get('final', 0)
                currency = price_info.get('currency', '')
                if currency == 'RUB': rub = final / 100
                elif currency == 'KZT': rub = final / 100 / 5.5
                elif currency == 'USD': rub = final / 100 * 90
                else: rub = 0
                result['price_rub'] = rub
                result['price_display'] = f"{rub:.0f} ₽" if rub > 0 else 'Free'
            else:
                result['price_display'] = 'Free'
    except:
        pass
    
    game_details_cache[appid] = result
    return result

def format_hours(hours):
    if hours < 1: return f"{int(hours * 60)} мин"
    if hours < 24: return f"{round(hours, 1)} ч"
    days = hours // 24
    rem = hours % 24
    if days < 30: return f"{int(days)} дн {int(rem)} ч"
    return f"{int(days // 30)} мес {int(days % 30)} дн"

class SteamAnalyzerApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Steam Profile Analyzer")
        self.window.geometry("520x420")
        self.window.configure(bg="#0d1117")
        self.window.resizable(False, False)
        self.setup_ui()
    
    def paste_text(self, event=None):
        try:
            text = self.window.clipboard_get()
            self.api_entry.delete(0, tk.END)
            self.api_entry.insert(0, text.strip())
        except:
            messagebox.showinfo("Буфер", "Буфер пуст")
    
    def paste_text_steam(self, event=None):
        try:
            text = self.window.clipboard_get()
            self.steam_entry.delete(0, tk.END)
            self.steam_entry.insert(0, text.strip())
        except:
            messagebox.showinfo("Буфер", "Буфер пуст")
    
    def setup_ui(self):
        title = tk.Label(self.window, text="🎮 Steam Profile Analyzer",
                        font=("Segoe UI", 18, "bold"), bg="#0d1117", fg="#4f8cc9")
        title.pack(pady=15)
        
        # API Key секция
        api_label = tk.Label(self.window, text="API Key:", bg="#0d1117", fg="#8896a4",
                           font=("Segoe UI", 10))
        api_label.pack(pady=(10, 2))
        
        # Контейнер для API ключа
        api_frame = tk.Frame(self.window, bg="#0d1117")
        api_frame.pack(pady=5)
        
        self.api_entry = tk.Entry(
            api_frame, width=35, bg="#1a1f26", fg="#e6edf3",
            insertbackground="#4f8cc9", font=("Consolas", 10),
            relief="flat", justify="center"
        )
        self.api_entry.pack(side=tk.LEFT, ipady=5)
        
        api_paste_btn = tk.Button(
            api_frame, text="📋", command=self.paste_text,
            bg="#4f8cc9", fg="white", font=("Segoe UI", 10),
            relief="flat", cursor="hand2", width=3
        )
        api_paste_btn.pack(side=tk.LEFT, padx=(5, 0), ipady=4)
        
        # Steam ID секция
        steam_label = tk.Label(self.window, text="Steam ID (steamID64):", bg="#0d1117", fg="#8896a4",
                             font=("Segoe UI", 10))
        steam_label.pack(pady=(15, 2))
        
        steam_frame = tk.Frame(self.window, bg="#0d1117")
        steam_frame.pack(pady=5)
        
        self.steam_entry = tk.Entry(
            steam_frame, width=35, bg="#1a1f26", fg="#e6edf3",
            insertbackground="#4f8cc9", font=("Consolas", 10),
            relief="flat", justify="center"
        )
        self.steam_entry.pack(side=tk.LEFT, ipady=5)
        
        steam_paste_btn = tk.Button(
            steam_frame, text="📋", command=self.paste_text_steam,
            bg="#4f8cc9", fg="white", font=("Segoe UI", 10),
            relief="flat", cursor="hand2", width=3
        )
        steam_paste_btn.pack(side=tk.LEFT, padx=(5, 0), ipady=4)
        
        # Запомнить
        self.remember_var = tk.BooleanVar(value=True)
        remember_cb = tk.Checkbutton(
            self.window, text="Запомнить данные",
            variable=self.remember_var,
            bg="#0d1117", fg="#8896a4",
            activebackground="#0d1117", activeforeground="#e6edf3",
            selectcolor="#1a1f26", font=("Segoe UI", 9)
        )
        remember_cb.pack(pady=12)
        
        # Кнопка анализа
        analyze_btn = tk.Button(
            self.window, text="🔍 Анализировать",
            command=self.analyze,
            bg="#4f8cc9", fg="white",
            font=("Segoe UI", 13, "bold"),
            relief="flat", cursor="hand2",
            padx=35, pady=10
        )
        analyze_btn.pack(pady=5)
        
        self.status_label = tk.Label(self.window, text="", bg="#0d1117", fg="#8896a4",
                                    font=("Segoe UI", 9))
        self.status_label.pack(pady=5)
        
        self.load_saved()
        self.api_entry.focus_set()
        
        self.window.update_idletasks()
        w = self.window.winfo_width()
        h = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() - w) // 2
        y = (self.window.winfo_screenheight() - h) // 2
        self.window.geometry(f"+{x}+{y}")
    
    def load_saved(self):
        config_path = os.path.join(os.path.expanduser("~"), ".steam_analyzer_config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    self.api_entry.insert(0, config.get('api_key', ''))
                    self.steam_entry.insert(0, config.get('steam_id', ''))
            except:
                pass
    
    def save_data(self):
        if self.remember_var.get():
            config_path = os.path.join(os.path.expanduser("~"), ".steam_analyzer_config.json")
            try:
                with open(config_path, 'w') as f:
                    json.dump({
                        'api_key': self.api_entry.get().strip(),
                        'steam_id': self.steam_entry.get().strip()
                    }, f)
            except:
                pass
    
    def analyze(self):
        api_key = self.api_entry.get().strip()
        steam_id = self.steam_entry.get().strip()
        
        if not api_key or not steam_id:
            messagebox.showerror("Ошибка", "Заполните оба поля!")
            return
        
        self.save_data()
        self.status_label.config(text="📊 Загружаю данные...", fg="#4f8cc9")
        self.window.update()
        
        self.generate_report(api_key, steam_id)
    
    def generate_report(self, api_key, steam_id):
        try:
            player = get_player_info(api_key, steam_id)
            if not player:
                messagebox.showerror("Ошибка", "Профиль не найден!\nПроверьте Steam ID.")
                return
            
            level = get_player_level(api_key, steam_id)
            friends = get_friends_count(api_key, steam_id)
            badges = get_badges(api_key, steam_id)
            games = get_owned_games(api_key, steam_id)
            
            played = [g for g in games if g.get('playtime_forever', 0) > 0]
            never_played = [g for g in games if g.get('playtime_forever', 0) == 0]
            played.sort(key=lambda x: x['playtime_forever'], reverse=True)
            top_10 = played[:10]
            
            total_ach = 0
            unlocked_ach = 0
            completed = 0
            for game in top_10:
                t, u = get_achievements(api_key, steam_id, game['appid'])
                game['total_ach'] = t
                game['unlocked_ach'] = u
                total_ach += t
                unlocked_ach += u
                if t > 0 and u == t:
                    completed += 1
            
            genres_counter = Counter()
            total_price = 0
            for game in top_10:
                details = get_game_details(game['appid'])
                game['details'] = details
                genres_counter.update(details['genres'])
                total_price += details.get('price_rub', 0)
            
            html = self.build_html(player, level, friends, badges, games, played,
                                  never_played, top_10, total_ach, unlocked_ach,
                                  completed, genres_counter, total_price, steam_id)
            
            filename = f"steam_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html)
            
            self.status_label.config(text=f"✅ Готово! {filename}", fg="#7dd87d")
            webbrowser.open('file://' + os.path.abspath(filename))
            
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def build_html(self, player, level, friends, badges, games, played, never_played,
                   top_10, total_ach, unlocked_ach, completed, genres_counter, total_price, steam_id):
        nickname = player.get('personaname', '?')
        avatar = player.get('avatarfull', '')
        created = datetime.fromtimestamp(player.get('timecreated', 0)).strftime('%d.%m.%Y')
        total_hours = sum(g['playtime_forever'] for g in played) / 60
        ach_pct = round(unlocked_ach / total_ach * 100, 1) if total_ach else 0
        badge_xp = sum(b.get('xp', 0) for b in badges)
        
        games_html = ""
        for idx, game in enumerate(top_10, 1):
            d = game.get('details', {})
            pt = game['playtime_forever'] / 60
            ap = round(game.get('unlocked_ach', 0) / game.get('total_ach', 1) * 100) if game.get('total_ach', 0) else 0
            icon = game.get('img_icon_url', '')
            ic = f"http://media.steampowered.com/steamcommunity/public/images/apps/{game['appid']}/{icon}.jpg"
            medal = '🥇' if idx == 1 else '🥈' if idx == 2 else '🥉' if idx == 3 else f'#{idx}'
            
            games_html += f'''
            <div class="game-card">
                <div class="rank">{medal}</div>
                <img src="{ic}" class="icon" onerror="this.style.visibility='hidden'">
                <div class="info">
                    <div class="name">{game['name']}</div>
                    <div class="meta">⏱ {format_hours(pt)} | 🏆 {ap}% | 💰 {d.get('price_display', 'Free')}</div>
                    <div class="genres">🏷 {', '.join(d.get('genres', [])[:3]) or '—'}</div>
                    <div class="progress"><div class="fill" style="width:{ap}%"></div></div>
                </div>
            </div>'''
        
        genres_html = ""
        max_c = max(genres_counter.values()) if genres_counter else 1
        for g, c in genres_counter.most_common(12):
            bp = int(c / max_c * 100)
            genres_html += f'<div class="genre-item"><span class="g-name">{g}</span><div class="g-bar"><div class="g-fill" style="width:{bp}%"></div></div><span class="g-count">{c}</span></div>'
        
        dust_html = ''.join(f'<span class="chip">{g["name"]}</span>' for g in never_played[:20]) or '<p>Все запускались! 🎉</p>'
        
        return f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><title>{nickname} — Steam Report</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0d1117;color:#e6edf3;font-family:'Segoe UI',sans-serif;padding:30px}}
.container{{max-width:950px;margin:0 auto}}
.header{{background:linear-gradient(135deg,#1a1f26,#0d1117);border:1px solid #2a313a;border-radius:18px;padding:35px;display:flex;gap:25px;align-items:center;margin-bottom:25px}}
.avatar{{width:110px;height:110px;border-radius:50%;border:4px solid #4f8cc9}}
h1{{color:#4f8cc9;font-size:30px;margin-bottom:8px}}
.sub{{color:#8896a4;font-size:13px;margin-bottom:3px}}
.stats{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin-bottom:25px}}
.s{{background:#1a1f26;border:1px solid #2a313a;border-radius:12px;padding:16px;text-align:center}}
.s .v{{font-size:24px;font-weight:bold;color:#4f8cc9}}
.s .l{{font-size:10px;color:#8896a4;text-transform:uppercase;margin-top:4px}}
.sec{{background:#1a1f26;border:1px solid #2a313a;border-radius:14px;padding:25px;margin-bottom:18px}}
.sec h2{{color:#4f8cc9;font-size:20px;margin-bottom:18px}}
.game-card{{display:flex;gap:15px;align-items:center;padding:14px;background:#0d1117;border:1px solid #2a313a;border-radius:10px;margin-bottom:8px}}
.rank{{font-size:20px;min-width:45px;text-align:center}}
.icon{{width:50px;height:50px;border-radius:6px}}
.info{{flex:1}}
.name{{font-weight:600;margin-bottom:4px}}
.meta{{color:#7dd87d;font-size:12px;margin-bottom:3px}}
.genres{{color:#8896a4;font-size:11px}}
.progress{{width:150px;height:6px;background:#2a313a;border-radius:3px;margin-top:5px;overflow:hidden}}
.fill{{height:100%;background:#4f8cc9;border-radius:3px}}
.genre-item{{display:flex;align-items:center;gap:12px;margin-bottom:10px}}
.g-name{{min-width:140px;font-size:13px}}
.g-bar{{flex:1;height:10px;background:#2a313a;border-radius:5px;overflow:hidden}}
.g-fill{{height:100%;background:linear-gradient(90deg,#4f8cc9,#7dd87d);border-radius:5px}}
.g-count{{color:#8896a4;font-size:12px;min-width:40px}}
.chip{{display:inline-block;padding:6px 14px;margin:4px;background:#252b31;border-radius:16px;font-size:12px;color:#8896a4}}
.footer{{text-align:center;color:#5a6672;font-size:11px;margin-top:25px}}
</style></head><body>
<div class="container">
<div class="header"><img src="{avatar}" class="avatar"><div>
<h1>{nickname}</h1>
<div class="sub">🆔 {steam_id}</div>
<div class="sub">📅 Создан: {created} | 🎖 Уровень: {level}</div>
<div class="sub">👥 Друзей: {friends} | 🏅 Значков: {len(badges)} | ✨ XP: {badge_xp:,}</div>
</div></div>
<div class="stats">
<div class="s"><div class="v">{len(games)}</div><div class="l">Игр</div></div>
<div class="s"><div class="v">{format_hours(total_hours)}</div><div class="l">Часов</div></div>
<div class="s"><div class="v">{ach_pct}%</div><div class="l">Ачивок</div></div>
<div class="s"><div class="v">{completed}</div><div class="l">100% игр</div></div>
<div class="s"><div class="v">{len(never_played)}</div><div class="l">Пылятся</div></div>
<div class="s"><div class="v">{total_price:.0f}₽</div><div class="l">Топ-10</div></div>
</div>
<div class="sec"><h2>🏆 Топ-10 игр</h2>{games_html}</div>
<div class="sec"><h2>📊 Жанры</h2>{genres_html if genres_html else '<p>Не удалось определить</p>'}</div>
<div class="sec"><h2>💤 Пылятся</h2>{dust_html}</div>
<div class="footer">Steam Analyzer v3.0 | {datetime.now().strftime('%d.%m.%Y %H:%M')}</div>
</div></body></html>'''
    
    def run(self):
        self.window.mainloop()

if __name__ == '__main__':
    app = SteamAnalyzerApp()
    app.run()