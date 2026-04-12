const video = document.getElementById("video");
const output = document.getElementById("output");

// 🎥 Camera
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        video.srcObject = stream;
    });

// 🔁 Auto detect
setInterval(async () => {
    try {
        const res = await fetch('/gesture');
        const data = await res.json();

        output.innerText = data.gesture;

    } catch {
        output.innerText = "Error";
    }
}, 1200);