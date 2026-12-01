from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def home():

    skills = [
        "Linux Administration",
        "Bash Scripting",
        "Python",
        "Networking",
        "Git and GitHub",
        "Flask",
        "SQL",
        "Cloud Computing",
        "Virtualisation"
    ]

    projects = [
        {
            "name": "Linux Network Scanner Dashboard",
            "description": "A network discovery dashboard for identifying active hosts and open ports.",
            "tools": "Linux, Bash, Nmap, PHP",
            "status": "Portfolio Project"
        },
        {
            "name": "Linux Server Monitoring Dashboard",
            "description": "A dashboard designed to monitor CPU, memory and server resources.",
            "tools": "Python, Flask, Linux, Psutil",
            "status": "Portfolio Project"
        },
        {
            "name": "Mobile Ordering Application",
            "description": "An ordering application designed to improve customer experience and outlet operations.",
            "tools": "Python, FastAPI, PostgreSQL",
            "status": "In Development"
        }
    ]

    return render_template(
        "index.html",
        skills=skills,
        projects=projects
    )


if __name__ == "__main__":
    app.run()
