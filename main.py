from datetime import datetime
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


# 4. 占いゲームの入力画面
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占いゲームの結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    birthday_str = request.form.get("birthday", "").strip()
    name = request.form.get("name", "").strip()

    rank_messages = {
        5: "楽しいことが起こります。きっと幸せに眠れます。",
        4: "素敵なことが起こります。夕飯が美味しいでしょう。",
        3: "普通のことが起こります。穏やかな日になるでしょう。",
        2: "不快なことが起こります。前を向けば道が開くでしょう。",
        1: "悲しいことが起こります。心当たりがあるのではないでしょうか。",
    }

    # 入力不備チェック（生年月日未入力・日付形式不正・名前未入力）
    if not birthday_str or not name:
        uranai_rank = 1
        message = "入力不備で占えませんでした"
        return render_template('uranai_play.html',
                               name=name if name else "未入力",
                               birthday=birthday_str if birthday_str else "未入力",
                               uranai_rank=uranai_rank,
                               message=message,
                               is_error=True)

    try:
        birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
    except ValueError:
        uranai_rank = 1
        message = "入力不備で占えませんでした"
        return render_template('uranai_play.html',
                               name=name,
                               birthday=birthday_str,
                               uranai_rank=uranai_rank,
                               message=message,
                               is_error=True)

    today_int = int(datetime.now().strftime("%Y%m%d"))
    birth_int = int(birth_date.strftime("%Y%m%d"))

    diff = abs(today_int - birth_int)
    index = (diff * len(name)) % 5
    results_table = [5, 1, 3, 2, 4]
    uranai_rank = results_table[index]
    message = rank_messages[uranai_rank]

    return render_template('uranai_play.html',
                           name=name,
                           birthday=birthday_str,
                           uranai_rank=uranai_rank,
                           message=message,
                           is_error=False)


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8800, debug=True)