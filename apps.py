from flask import Flask, render_template_string, jsonify, request, session
import random

app = Flask(__name__)
app.secret_key = "hangman_secret_key_for_vscode"

WORD_BANK = [
    {"word": "PYTHON", "category": "Programming"},
    {"word": "DEVELOPER", "category": "Careers"},
    {"word": "DATABASE", "category": "Technology"},
    {"word": "FLASK", "category": "Web Frameworks"},
    {"word": "ALGORITHM", "category": "Computer Science"},
    {"word": "JAVASCRIPT", "category": "Programming"},
    {"word": "HANGMAN", "category": "Games"},
    {"word": "INTERFACE", "category": "Design"},
]

MAX_LIVES = 6

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Python Hangman Game</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        body { background: #1e1e2e; color: #cdd6f4; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
        .game-container { background: #181825; padding: 2rem; border-radius: 16px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5); text-align: center; width: 90%; max-width: 480px; }
        h1 { margin-top: 0; color: #89b4fa; }
        .category { color: #a6adc8; font-size: 1.1rem; }
        .hangman-box { margin: 1rem 0; }
        .hangman-svg line, .hangman-svg circle { fill: transparent; stroke: #cdd6f4; stroke-width: 4; stroke-linecap: round; }
        .hangman-svg .base { stroke: #585b70; }
        .hangman-svg .figure { display: none; stroke: #f38ba8; }
        .word-display { font-size: 2rem; font-weight: bold; letter-spacing: 8px; margin: 1.5rem 0; color: #a6e3a1; }
        .lives-info { font-weight: 600; margin-bottom: 0.5rem; }
        .message { min-height: 24px; color: #f9e2af; font-size: 1rem; margin-bottom: 1.5rem; }
        .keyboard { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-bottom: 1.5rem; }
        .key-btn { background: #313244; color: #cdd6f4; border: none; border-radius: 6px; padding: 10px 14px; font-size: 1rem; font-weight: bold; cursor: pointer; transition: all 0.2s; }
        .key-btn:hover:not(:disabled) { background: #89b4fa; color: #11111b; }
        .key-btn:disabled { background: #45475a; color: #6c7086; cursor: not-allowed; opacity: 0.6; }
        .btn { background: #89b4fa; color: #11111b; border: none; padding: 12px 24px; font-size: 1rem; font-weight: bold; border-radius: 8px; cursor: pointer; transition: transform 0.1s, background 0.2s; }
        .btn:hover { background: #b4befe; transform: scale(1.03); }
    </style>
</head>
<body>
    <div class="game-container">
        <h1>🐍 Hangman Game</h1>
        <p class="category">Category: <span id="category-display">-</span></p>

        <div class="hangman-box">
            <svg height="250" width="200" class="hangman-svg">
                <line x1="10" y1="240" x2="150" y2="240" class="base" />
                <line x1="40" y1="240" x2="40" y2="20" class="base" />
                <line x1="40" y1="20" x2="120" y2="20" class="base" />
                <line x1="120" y1="20" x2="120" y2="50" class="base" />

                <circle cx="120" cy="70" r="20" class="figure part-1" />
                <line x1="120" y1="90" x2="120" y2="150" class="figure part-2" />
                <line x1="120" y1="110" x2="90" y2="130" class="figure part-3" />
                <line x1="120" y1="110" x2="150" y2="130" class="figure part-4" />
                <line x1="120" y1="150" x2="90" y2="190" class="figure part-5" />
                <line x1="120" y1="150" x2="150" y2="190" class="figure part-6" />
            </svg>
        </div>

        <div id="word-display" class="word-display">_ _ _ _</div>
        <div class="lives-info">
            Lives remaining: <span id="lives-count">6</span> / <span id="max-lives">6</span>
        </div>
        <p id="message" class="message">Click any letter to start!</p>
        <div id="keyboard" class="keyboard"></div>
        <button id="reset-btn" class="btn">New Game</button>
    </div>

    <script>
        document.addEventListener("DOMContentLoaded", () => {
            const wordDisplay = document.getElementById("word-display");
            const categoryDisplay = document.getElementById("category-display");
            const livesCount = document.getElementById("lives-count");
            const maxLives = document.getElementById("max-lives");
            const messageDisplay = document.getElementById("message");
            const keyboardContainer = document.getElementById("keyboard");
            const resetBtn = document.getElementById("reset-btn");

            function createKeyboard() {
                keyboardContainer.innerHTML = "";
                for (let i = 65; i <= 90; i++) {
                    const letter = String.fromCharCode(i);
                    const btn = document.createElement("button");
                    btn.textContent = letter;
                    btn.classList.add("key-btn");
                    btn.id = `key-${letter}`;
                    btn.addEventListener("click", () => makeGuess(letter));
                    keyboardContainer.appendChild(btn);
                }
            }

            async function startNewGame() {
                createKeyboard();
                try {
                    const response = await fetch("/api/new-game", { method: "POST" });
                    const data = await response.json();
                    updateUI(data);
                } catch (err) {
                    messageDisplay.textContent = "Error communicating with server.";
                }
            }

            async function makeGuess(letter) {
                try {
                    const response = await fetch("/api/guess", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ letter: letter })
                    });
                    const data = await response.json();
                    updateUI(data);
                } catch (err) {
                    messageDisplay.textContent = "Error sending guess.";
                }
            }

            function updateUI(data) {
                wordDisplay.textContent = data.masked_word;
                categoryDisplay.textContent = data.category;
                livesCount.textContent = data.lives;
                maxLives.textContent = data.max_lives;
                messageDisplay.textContent = data.message;

                data.guessed_letters.forEach(letter => {
                    const btn = document.getElementById(`key-${letter}`);
                    if (btn) btn.disabled = true;
                });

                const wrongGuesses = data.max_lives - data.lives;
                for (let i = 1; i <= data.max_lives; i++) {
                    const part = document.querySelector(`.part-${i}`);
                    if (part) {
                        part.style.display = i <= wrongGuesses ? "block" : "none";
                    }
                }

                if (data.game_over) {
                    const buttons = keyboardContainer.querySelectorAll("button");
                    buttons.forEach(btn => btn.disabled = true);
                }
            }

            document.addEventListener("keydown", (e) => {
                const letter = e.key.toUpperCase();
                if (/^[A-Z]$/.test(letter)) {
                    const btn = document.getElementById(`key-${letter}`);
                    if (btn && !btn.disabled) {
                        makeGuess(letter);
                    }
                }
            });

            resetBtn.addEventListener("click", startNewGame);
            startNewGame();
        });
    </script>
</body>
</html>
"""


def get_game_state(message=""):
    word = session.get("word", "")
    guessed = set(session.get("guessed", []))
    lives = session.get("lives", MAX_LIVES)

    masked_word = [letter if letter in guessed else "_" for letter in word]
    won = all(letter in guessed for letter in word)
    lost = lives <= 0
    game_over = won or lost

    display_word = " ".join(word if lost else masked_word)

    return {
        "masked_word": display_word,
        "category": session.get("category", "General"),
        "lives": lives,
        "max_lives": MAX_LIVES,
        "guessed_letters": list(guessed),
        "game_over": game_over,
        "won": won,
        "lost": lost,
        "target_word": word if game_over else None,
        "message": message,
    }


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/new-game", methods=["POST"])
def new_game():
    item = random.choice(WORD_BANK)
    session["word"] = item["word"].upper()
    session["category"] = item["category"]
    session["guessed"] = []
    session["lives"] = MAX_LIVES
    return jsonify(get_game_state("New game started! Good luck."))


@app.route("/api/guess", methods=["POST"])
def guess():
    data = request.get_json()
    letter = data.get("letter", "").upper()

    if not letter or len(letter) != 1 or not letter.isalpha():
        return jsonify({"error": "Invalid letter"}), 400

    word = session.get("word", "")
    guessed = session.get("guessed", [])
    lives = session.get("lives", MAX_LIVES)

    if lives <= 0 or all(char in guessed for char in word):
        return jsonify(get_game_state("Game is already over!"))

    if letter in guessed:
        return jsonify(get_game_state(f"You already guessed '{letter}'."))

    guessed.append(letter)
    session["guessed"] = guessed

    if letter in word:
        msg = f"Nice! '{letter}' is in the word."
    else:
        lives -= 1
        session["lives"] = lives
        msg = f"Sorry, '{letter}' is not in the word."

    state = get_game_state(msg)

    if state["won"]:
        state["message"] = "🎉 Congratulations! You won!"
    elif state["lost"]:
        state["message"] = f"💀 Game Over! The word was {word}."

    return jsonify(state)


if __name__ == "__main__":
    app.run(debug=True, port=5000)