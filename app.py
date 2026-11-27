from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Simple Python list to store complaints
complaints = []


@app.route("/")
def home():
    status_filter = request.args.get("status", "all").lower()
    query = request.args.get("q", "").strip().lower()

    open_count = sum(1 for c in complaints if c["status"] == "Open")
    resolved_count = sum(1 for c in complaints if c["status"] == "Resolved")

    filtered = []
    for idx, c in enumerate(complaints):
        if status_filter == "open" and c["status"] != "Open":
            continue
        if status_filter == "resolved" and c["status"] != "Resolved":
            continue
        if query and not (
            query in c["name"].lower()
            or query in c["room"].lower()
            or query in c["issue"].lower()
            or query in c["category"].lower()
        ):
            continue
        filtered.append((idx, c))

    return render_template(
        "index.html",
        complaints=filtered,
        total_count=len(complaints),
        open_count=open_count,
        resolved_count=resolved_count,
        status_filter=status_filter,
        query=request.args.get("q", ""),
    )


@app.route("/add", methods=["POST"])
def add_complaint():
    name = request.form.get("name", "").strip()
    room = request.form.get("room", "").strip()
    category = request.form.get("category", "Other").strip() or "Other"
    priority = request.form.get("priority", "Medium").strip() or "Medium"
    issue = request.form.get("issue", "").strip()

    if name and room and issue:
        complaints.insert(
            0,
            {
                "name": name,
                "room": room,
                "category": category,
                "priority": priority,
                "issue": issue,
                "status": "Open",
                "created_at": datetime.now().strftime("%d %b, %I:%M %p"),
            },
        )
    return redirect(url_for("home"))


@app.route("/resolve/<int:index>", methods=["POST"])
def resolve_complaint(index):
    if 0 <= index < len(complaints):
        current = complaints[index]["status"]
        complaints[index]["status"] = "Resolved" if current == "Open" else "Open"
    return redirect(request.referrer or url_for("home"))


@app.route("/delete/<int:index>", methods=["POST"])
def delete_complaint(index):
    if 0 <= index < len(complaints):
        complaints.pop(index)
    return redirect(request.referrer or url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
