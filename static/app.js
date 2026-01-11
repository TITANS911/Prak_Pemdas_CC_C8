let pollInterval = null;

async function getAPI(url) {
    try {
        const res = await fetch(url);
        return await res.json();
    } catch (err) {
        console.error("GET ERROR", err);
        return null;
    }
}


async function updateData() {
    const data = await getAPI("/api/data");
    
    if (!data) {
        console.error("Failed to fetch data");
        document.getElementById("gasStatus").innerText = "BERSIH";
        document.getElementById("gasStatus").className = "badge green";
        return;
    }

    const gasStatus = data.gas_status || "OK";
    const gasPPM = data.gas_ppm || 0;
    
    console.log("[DEBUG] Gas Status:", gasStatus, "PPM:", gasPPM);
    
    let gasDisplay = "BERSIH";
    let gasClass = "green";
    
    if (gasStatus === "WARNING" || gasStatus === "DANGER") {
        gasDisplay = "BAU";
        gasClass = "red";
        console.log("[DEBUG] -> Menampilkan BAU");
    } else {
        console.log("[DEBUG] -> Menampilkan BERSIH");
    }
    
    document.getElementById("gasStatus").innerText = gasDisplay;
    document.getElementById("gasStatus").className = "badge " + gasClass;

    const rgb = data.rgb_delta || { r: 0, g: 0, b: 0 };
    const r = rgb.r || 0;
    const g = rgb.g || 0;
    const b = rgb.b || 0;

    document.getElementById("colorText").innerText = 
        `R:${r} G:${g} B:${b}`;

    const colorBar = document.getElementById("colorBar");
    colorBar.style.backgroundColor = `rgb(${r}, ${g}, ${b})`;
    let colorPercent = Math.min((r + g + b) / 600 * 100, 100);
    colorBar.style.width = colorPercent + "%";

    const detectedClass = (data.detected_class || "unknown").toUpperCase();
    document.getElementById("detectedClass").innerText = detectedClass;
    document.getElementById("detectedClass").className = 
        "badge " + (data.detected_class === "organik" ? "green" : (data.detected_class === "b3" ? "red" : "blue"));
}

function startPolling() {
    updateData();
    
    pollInterval = setInterval(updateData, 500);
    console.log("✓ Polling started (500ms)");
}

function stopPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
        pollInterval = null;
        console.log("✓ Polling stopped");
    }
}

document.addEventListener("DOMContentLoaded", function() {
    startPolling();
});


window.addEventListener("beforeunload", function() {
    stopPolling();
});
