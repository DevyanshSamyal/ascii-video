const canvas = document.getElementById("ascii-canvas");
const ctx = canvas.getContext("2d");
const status = document.getElementById("status");

const BG = "rgb(5, 5, 20)";
const INK = "rgb(240, 220, 205)";
const FONT_SIZE = 11;

let data;
let appear;
let startTime;


// Load the generated ASCII frames
async function loadFrames() {
    try {
        const response = await fetch("./frames.json");

        if (!response.ok) {
            throw new Error("Could not load frames.json");
        }

        data = await response.json();

        initializeCanvas();
        initializeReveal();

        //status.textContent = "Playing";

        startTime = performance.now();
        requestAnimationFrame(animate);

    } catch (error) {
        console.error(error);
        status.textContent = "Failed to load ASCII video.";
    }
}


// Configure canvas dimensions and font
function initializeCanvas() {
    ctx.font = `${FONT_SIZE}px monospace`;
    ctx.textBaseline = "top";

    const cellWidth = ctx.measureText("M").width;
    const lineHeight = FONT_SIZE * 1.3;

    canvas.width = Math.ceil(data.cols * cellWidth);
    canvas.height = Math.ceil(data.rows * lineHeight);

    ctx.font = `${FONT_SIZE}px monospace`;

    data.cellWidth = cellWidth;
    data.lineHeight = lineHeight;
}


// Assign a random reveal threshold to every character
function initializeReveal() {
    appear = Array.from(
        { length: data.rows },
        () => Array.from(
            { length: data.cols },
            () => Math.random()
        )
    );
}


// Draw one ASCII frame
function drawFrame(frame, reveal) {
    ctx.fillStyle = BG;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = INK;

    const lines = frame.split("\n");

    for (let row = 0; row < data.rows; row++) {
        for (let col = 0; col < data.cols; col++) {

            const character = lines[row][col];

            if (
                character !== " " &&
                appear[row][col] <= reveal
            ) {
                ctx.fillText(
                    character,
                    col * data.cellWidth,
                    row * data.lineHeight
                );
            }
        }
    }
}


// Animation loop
function animate(now) {
    const elapsed = (now - startTime) / 1000;

    const reveal = Math.min(1, elapsed / data.intro);

    const frameIndex =
        Math.floor(elapsed * data.fps) % data.frames.length;

    drawFrame(data.frames[frameIndex], reveal);

    requestAnimationFrame(animate);
}


loadFrames();