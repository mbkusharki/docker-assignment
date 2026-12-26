import hashlib
import os
from datetime import datetime, timezone

import redis
from flask import Flask, render_template_string, request


app = Flask(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))


def redis_client():
    return redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        decode_responses=True,
        socket_connect_timeout=2,
    )


def calculate_score(first_name, second_name):
    names = "".join(sorted((first_name.strip().lower(), second_name.strip().lower())))
    digest = hashlib.sha256(names.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % 51 + 50


PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Love Calculator</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center;
      font-family: Arial, sans-serif; color: #2d1b2e;
      background: linear-gradient(135deg, #fff0f5, #f6d5e3);
    }
    .card { width: min(92vw, 520px); padding: 2.5rem; background: white;
      border-radius: 24px; box-shadow: 0 18px 50px rgba(99, 35, 65, .18); }
    h1 { margin-top: 0; color: #b52f64; }
    p { line-height: 1.5; }
    label { display: block; margin-top: 1rem; font-weight: bold; }
    input { width: 100%; margin-top: .4rem; padding: .85rem; border: 1px solid #e2b8c9;
      border-radius: 10px; font-size: 1rem; }
    button { width: 100%; margin-top: 1.5rem; padding: .9rem; border: 0; border-radius: 10px;
      background: #b52f64; color: white; font-size: 1rem; font-weight: bold; cursor: pointer; }
    button:hover { background: #8e234e; }
    .result { margin-top: 1.5rem; padding: 1rem; border-radius: 12px; background: #fff0f5;
      text-align: center; font-size: 1.15rem; }
    .score { display: block; margin: .4rem 0; color: #b52f64; font-size: 3rem; font-weight: bold; }
    .muted { color: #755d6d; font-size: .9rem; }
  </style>
</head>
<body>
  <main class="card">
    <h1>Love Calculator 💕</h1>
    <p>Enter two names to calculate a fun compatibility score.</p>
    <form method="post">
      <label for="first_name">First name</label>
      <input id="first_name" name="first_name" value="{{ first_name }}" required>
      <label for="second_name">Second name</label>
      <input id="second_name" name="second_name" value="{{ second_name }}" required>
      <button type="submit">Calculate compatibility</button>
    </form>
    {% if score is not none %}
      <div class="result">
        {{ first_name }} + {{ second_name }}
        <span class="score">{{ score }}%</span>
        compatibility
      </div>
    {% endif %}
    <p class="muted">Each calculation is saved to Redis through Docker Compose.</p>
  </main>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    first_name = request.form.get("first_name", "").strip()
    second_name = request.form.get("second_name", "").strip()
    score = None

    if first_name and second_name:
        score = calculate_score(first_name, second_name)
        record = f"{datetime.now(timezone.utc).isoformat()}|{first_name}|{second_name}|{score}"
        try:
            redis_client().lpush("love_calculations", record)
        except redis.RedisError:
            app.logger.warning("Redis is unavailable; calculation was not persisted.")

    return render_template_string(PAGE, first_name=first_name, second_name=second_name, score=score)


@app.get("/health")
def health():
    try:
        redis_client().ping()
        return {"status": "healthy", "redis": "connected"}
    except redis.RedisError:
        return {"status": "degraded", "redis": "unavailable"}, 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
