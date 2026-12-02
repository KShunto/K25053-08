from datetime import date
import hashlib
from flask import Flask, request, render_template
import random  # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')

@app.route('/uranai')
def uranai():
    # 占い画面のテンプレートを呼び出し
    return render_template('uranai_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # <input type="checkbox" id="is_settai" name="is_settai">
    is_settai = request.form.get("is_settai") is not None

    # CPUの手を決定（接待モード時はプレイヤーが勝つ手を出す）
    if is_settai:
        if not hand:
            hand = "rock"
        win_map = {
            "rock": "scissor",
            "scissor": "paper",
            "paper": "rock",
        }
        cpu = win_map[hand]
    else:
        cpu = random.choice(["rock", "scissor", "paper"])

    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)

# 5. 占いゲームの結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    raw_month = request.form.get("month", "").strip()
    raw_day = request.form.get("day", "").strip()

    # どちらかが空欄の場合
    if raw_month == "" or raw_day == "":
        return render_template('uranai_form.html',
                               error_message="空欄がないように入力してください。",
                               month=raw_month,
                               day=raw_day)

    # 整数変換チェック
    try:
        month = int(raw_month)
        day = int(raw_day)
    except ValueError:
        return render_template('uranai_form.html',
                               error_message="存在する日にちを入力してください。",
                               month=raw_month,
                               day=raw_day)

    # 存在する月・日かチェック
    max_days_by_month = {
        1: 31,
        2: 28,
        3: 31,
        4: 30,
        5: 31,
        6: 30,
        7: 31,
        8: 31,
        9: 30,
        10: 31,
        11: 30,
        12: 31,
    }

    if month < 1 or month > 12 or day < 1 or day > max_days_by_month[month]:
        return render_template('uranai_form.html',
                               error_message="存在する日にちを入力してください。",
                               month=raw_month,
                               day=raw_day)

    today = date.today()
    seed_text = f"uranai:{today.isoformat()}:{month}:{day}"
    digest = hashlib.sha256(seed_text.encode("utf-8")).digest()
    idx = int.from_bytes(digest, "big") % 7

    fortunes = ["大吉", "中吉", "吉", "小吉", "末吉", "凶", "大凶"]
    fortune_classes = ["daikichi", "chukichi", "kichi", "shokichi", "suekichi", "kyo", "daikyo"]

    fortune = fortunes[idx]
    fortune_class = fortune_classes[idx]
    is_good = fortune in ["大吉", "中吉", "吉", "小吉", "末吉"]

    return render_template('uranai_play.html',
                           month=month,
                           day=day,
                           fortune=fortune,
                           fortune_class=fortune_class,
                           is_good=is_good)

if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8800, debug=True)