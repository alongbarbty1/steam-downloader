from flask import Flask, request, Response, send_from_directory
import subprocess, os, threading, queue, json

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

progress_queue = queue.Queue()

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>🔥 Powerful Video Downloader</title>
<style>
body { background:#0f172a;color:#e5e7eb;font-family:Arial;
display:flex;justify-content:center;padding-top:40px }
.box { background:#020617;padding:25px;border-radius:12px;
width:520px;box-shadow:0 0 30px rgba(0,0,0,.6) }
input,button { width:100%;padding:12px;margin-top:10px;border-radius:6px;border:none }
button { background:#2563eb;color:white;font-size:16px;cursor:pointer }
button:hover { background:#1d4ed8 }
.progress { margin-top:10px;color:#22c55e }
.file { margin-top:6px }
a { color:#38bdf8;text-decoration:none }
</style>
</head>
<body>
<div class="box">
<h2>🚀 All-in-One Downloader</h2>

<input id="url" placeholder="Paste video / m3u8 URL">
<button onclick="start()">Start Download</button>

<div id="progress" class="progress"></div>

<h3>📂 Downloaded Files</h3>
<div id="files"></div>
</div>

<script>
function start(){
 fetch("/",{
  method:"POST",
  headers:{'Content-Type':'application/x-www-form-urlencoded'},
  body:"url="+encodeURIComponent(document.getElementById("url").value)
 })
}

const evt = new EventSource("/progress");
evt.onmessage = e => {
 document.getElementById("progress").innerText = e.data;
 loadFiles();
};

function loadFiles(){
 fetch("/files").then(r=>r.json()).then(d=>{
  let html="";
  d.forEach(f=>{
   html+=`<div class="file"><a href="/download/${f}">${f}</a></div>`;
  });
  document.getElementById("files").innerHTML=html;
 });
}
loadFiles();
</script>
</body>
</html>
"""

def run_download(url):
    cmd = [
        "yt-dlp",
        "--newline",
        "-f", "bv*+ba/b",
        "--merge-output-format", "mp4",
        "-o", f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
        url
    ]

    process = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )

    for line in process.stdout:
        if "%" in line:
            progress_queue.put(line.strip())

@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        threading.Thread(target=run_download, args=(url,), daemon=True).start()
    return HTML

@app.route("/progress")
def progress():
    def stream():
        while True:
            msg = progress_queue.get()
            yield f"data: {msg}\n\n"
    return Response(stream(), mimetype="text/event-stream")

@app.route("/files")
def files():
    return json.dumps(os.listdir(DOWNLOAD_DIR))

@app.route("/download/<path:name>")
def download(name):
    return send_from_directory(DOWNLOAD_DIR, name, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
