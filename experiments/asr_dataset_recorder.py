import json
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

folder = Path("results/asr_holdout")
folder.mkdir(parents=True, exist_ok=True, mode=0o700)

references = [
    "Ribozom protein sentezler.",
    "Mayoz bölünmede kromozom sayısı yarıya iner.",
    "Nefron böbreğin işlevsel birimidir.",
    "Mutualizm iki canlının da yarar sağladığı ilişkidir.",
    "Bakteriler prokaryot hücre yapısına sahiptir.",
    "Glikoliz sitoplazmada gerçekleşir.",
    "Bugün hava çok güzel.",
    ""
]

(folder / "references.json").write_text(
    json.dumps(references, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

HTML = """
<!DOCTYPE html>
<html lang="tr">
<meta charset="utf-8">
<title>Guldia ASR Dataset</title>

<body style="font:20px Arial;max-width:750px;margin:60px auto">

<h2>Güldia — ASR Doğrulama Veri Seti</h2>

<select id="test" style="font-size:18px"></select>

<h3 id="sentence"></h3>

<button id="record">Kaydı başlat</button>
<button id="save" disabled>Kaydet</button>

<p id="status"></p>

<audio id="preview" controls></audio>

<script>

const references = __REFERENCES__;

const select = document.getElementById("test");
const record = document.getElementById("record");
const save = document.getElementById("save");
const status = document.getElementById("status");
const preview = document.getElementById("preview");

let recorder, stream, blob;
let chunks = [];
let recordedIndex;
let previewURL;

references.forEach((text, i) => {
    select.add(new Option("Test " + (i+1), i));
});

function showSentence() {
    document.getElementById("sentence").textContent =
        references[Number(select.value)] ||
        "3 saniye boyunca sessiz kal.";
}

select.onchange = () => {
    blob = null;
    save.disabled = true;
    showSentence();
};

showSentence();

record.onclick = async () => {

    if (recorder && recorder.state === "recording") {
        recorder.stop();
        record.disabled = true;
        return;
    }

    try {
        stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                channelCount: 1,
                echoCancellation: true,
                noiseSuppression: true
            }
        });

        recordedIndex = Number(select.value);
        select.disabled = true;
        save.disabled = true;

        chunks = [];

        recorder = new MediaRecorder(stream, {
            mimeType: "audio/webm;codecs=opus"
        });

        recorder.ondataavailable = e => chunks.push(e.data);

        recorder.onstop = () => {

            stream.getTracks().forEach(t => t.stop());

            blob = new Blob(chunks, {
                type: recorder.mimeType
            });

            if (previewURL)
                URL.revokeObjectURL(previewURL);

            previewURL = URL.createObjectURL(blob);
            preview.src = previewURL;

            record.disabled = false;
            record.textContent = "Tekrar kaydet";
            save.disabled = false;

            status.textContent =
                "Kaydı dinle ve doğruysa kaydet.";
        };

        recorder.start();
        record.textContent = "Kaydı bitir";
        status.textContent = "Kayıt yapılıyor...";

    } catch (e) {
        if (stream)
            stream.getTracks().forEach(t => t.stop());

        select.disabled = false;
        status.textContent = e.message;
    }
};

save.onclick = async () => {

    save.disabled = true;

    try {

        const response = await fetch(
            "/record/" + (recordedIndex + 1),
            {
                method: "POST",
                body: blob
            }
        );

        if (!response.ok)
            throw new Error("Kayıt başarısız");

        status.textContent =
            "Test " + (recordedIndex+1) + " kaydedildi.";

        blob = null;
        select.disabled = false;
        record.textContent = "Kaydı başlat";

        if (recordedIndex < references.length - 1) {
            select.value = recordedIndex + 1;
            showSentence();
        }

    } catch (e) {
        save.disabled = false;
        status.textContent = e.message;
    }
};

</script>
</body>
</html>
"""

HTML = HTML.replace(
    "__REFERENCES__",
    json.dumps(references, ensure_ascii=False)
)


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        self.send_response(200)
        self.send_header(
            "Content-Type", "text/html; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def do_POST(self):

        try:
            index = int(self.path.rsplit("/", 1)[-1])
            size = int(self.headers["Content-Length"])

            assert self.path == f"/record/{index}"
            assert 1 <= index <= len(references)
            assert 0 < size <= 5_000_000

        except (ValueError, KeyError, AssertionError):
            self.send_error(400)
            return

        audio = self.rfile.read(size)

        target = folder / f"test_{index:02d}.webm"
        target.write_bytes(audio)
        target.chmod(0o600)

        print("[SAVED]", target, len(audio), flush=True)

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")


print("ASR DATASET RECORDER: HAZIR")
print("http://localhost:7870")

HTTPServer(
    ("127.0.0.1", 7870), Handler
).serve_forever()
