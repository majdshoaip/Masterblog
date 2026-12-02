import json
import os
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
POSTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posts.json")


def load_posts():
    """Read and return the list of blog posts from posts.json."""
    if not os.path.exists(POSTS_FILE):
        return []
    try:
        with open(POSTS_FILE, "r", encoding="utf-8") as file:
            raw_content = file.read().strip()
            if not raw_content:
                return []
            data = json.loads(raw_content)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_posts(posts):
    """Write the list of blog posts to posts.json."""
    with open(POSTS_FILE, "w", encoding="utf-8") as file:
        json.dump(posts, file, indent=4, ensure_ascii=False)


def fetch_post_by_id(post_id):
    """Find and return a single post matching post_id, or None."""
    posts = load_posts()
    for post in posts:
        if post.get("id") == post_id:
            return post
    return None


@app.route("/")
def index():
    posts = load_posts()
    return render_template("index.html", posts=posts)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        posts = load_posts()
        new_id = max((post["id"] for post in posts), default=0) + 1
        new_post = {
            "id": new_id,
            "author": request.form.get("author", "").strip(),
            "title": request.form.get("title", "").strip(),
            "content": request.form.get("content", "").strip(),
            "likes": 0,
        }
        posts.append(new_post)
        save_posts(posts)
        return redirect(url_for("index"))
    return render_template("add.html")


@app.route("/delete/<int:post_id>", methods=["GET", "POST"])
def delete(post_id):
    posts = load_posts()
    updated_posts = [post for post in posts if post.get("id") != post_id]
    if len(updated_posts) != len(posts):
        save_posts(updated_posts)
    return redirect(url_for("index"))


@app.route("/update/<int:post_id>", methods=["GET", "POST"])
def update(post_id):
    post = fetch_post_by_id(post_id)
    if post is None:
        return "Post not found", 404
    if request.method == "POST":
        posts = load_posts()
        for item in posts:
            if item.get("id") == post_id:
                item["author"] = request.form.get("author", "").strip()
                item["title"] = request.form.get("title", "").strip()
                item["content"] = request.form.get("content", "").strip()
                break
        save_posts(posts)
        return redirect(url_for("index"))
    return render_template("update.html", post=post)


@app.route("/like/<int:post_id>", methods=["GET", "POST"])
def like(post_id):
    posts = load_posts()
    for post in posts:
        if post.get("id") == post_id:
            post["likes"] = post.get("likes", 0) + 1
            save_posts(posts)
            break
    return redirect(url_for("index"))


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
