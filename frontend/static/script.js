
// FINOVA WEBSITE BRANDING

document.title = "FINOVA | Smart Finance";
console.log("Welcome to FINOVA!");

let selectedType = "FD";

const depositButtons = document.querySelectorAll(".deposit-option");
const amountInput = document.getElementById("amount");
const amountLabel = document.getElementById("amountLabel");
const resultsContainer = document.getElementById("results");
const form = document.getElementById("recommendationForm");
const searchButton = document.getElementById("searchButton");

// FD / RD selection

depositButtons.forEach(button => {
    button.addEventListener("click", () => {

        depositButtons.forEach(item => {
            item.classList.remove("active");
        });

        button.classList.add("active");
        selectedType = button.dataset.type;

        if (selectedType === "FD") {
            amountLabel.textContent = "Investment amount (₹)";
            amountInput.placeholder = "10000";
        } else {
            amountLabel.textContent = "Monthly deposit (₹)";
            amountInput.placeholder = "1000";
        }

        resultsContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">₹</div>
                <h3>Ready for a new comparison?</h3>
                <p>Enter your details to explore matching options.</p>
            </div>
        `;
    });
});

// Recommendation form

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    const amount = Number(amountInput.value);
    const tenure = Number(document.getElementById("tenure").value);

    if (
        !Number.isFinite(amount) ||
        amount <= 0 ||
        !Number.isInteger(tenure) ||
        tenure <= 0
    ) {
        alert("Please enter a valid amount and duration.");
        return;
    }

    searchButton.disabled = true;
    searchButton.textContent = "Finding options...";

    resultsContainer.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">✦</div>
            <h3>Exploring your options...</h3>
            <p>Finova is comparing the available deposit records.</p>
        </div>
    `;

    try {

        const response = await fetch("/api/recommend", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                deposit_type: selectedType,
                amount: amount,
                tenure_months: tenure
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to fetch recommendations."
            );
        }

        displayResults(data.results || []);

    } catch (error) {

        resultsContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">!</div>
                <h3>Something went wrong</h3>
                <p>${escapeHTML(error.message)}</p>
            </div>
        `;

        console.error("FINOVA error:", error);

    } finally {

        searchButton.disabled = false;
        searchButton.innerHTML = 'Find my options <span>↗</span>';
    }
});

// Display recommendations and bank-wise pie chart

function displayResults(results) {

    if (!results.length) {
        resultsContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">⌕</div>
                <h3>No matching options found</h3>
                <p>Try another amount or deposit duration.</p>
            </div>
        `;
        return;
    }

    // Count matching options from each bank

    const bankCounts = {};

    results.forEach(item => {
        const bank = item.bank_name || "Unknown Bank";
        bankCounts[bank] = (bankCounts[bank] || 0) + 1;
    });

    const bankEntries = Object.entries(bankCounts);

    const colors = [
        "#39e58c",
        "#a3e635",
        "#22c55e",
        "#14b8a6",
        "#84cc16",
        "#65a30d"
    ];

    // Calculate pie chart sections

    let angle = 0;

    const segments = bankEntries.map(([bank, count], index) => {

        const start = angle;
        angle += (count / results.length) * 360;

        return `${colors[index % colors.length]} ${start}deg ${angle}deg`;
    });

    // Create chart legend

    const legend = bankEntries.map(([bank, count], index) => `
        <div class="bank-legend-item">
            <span
                class="legend-dot"
                style="background:${colors[index % colors.length]}"
            ></span>

            <span>${escapeHTML(bank)}</span>

            <strong>${count} options</strong>
        </div>
    `).join("");

    // Pie chart HTML

    const chartHTML = `
        <section class="bank-distribution">

            <h3>Bank-wise Distribution</h3>

            <p>
                Distribution of ${results.length} matching options
            </p>

            <div class="bank-chart-layout">

                <div
                    class="bank-pie"
                    role="img"
                    aria-label="Bank distribution pie chart"
                    style="background:conic-gradient(${segments.join(",")})"
                ></div>

                <div class="bank-legend">
                    ${legend}
                </div>

            </div>

        </section>
    `;

    // Recommendation cards

    const cards = results.map(item => {

        const maturity = Number(item.maturity_amount);
        const interest = Number(item.interest_earned);
        const rate = Number(item.interest_rate);

        return `
            <article class="result-card">

                <div class="result-card-top">

                    <h4>${escapeHTML(item.bank_name)}</h4>

                    <span class="rate-tag">
                        ${Number.isFinite(rate) ? rate.toFixed(2) : "—"}%
                    </span>

                </div>

                <div class="result-stats">

                    <div class="result-stat">
                        <span>Amount invested</span>
                        <strong>
                            ${formatMoney(
                                item.principal ?? item.invested_amount
                            )}
                        </strong>
                    </div>

                    <div class="result-stat">
                        <span>Estimated interest</span>
                        <strong>${formatMoney(interest)}</strong>
                    </div>

                    <div class="result-stat">
                        <span>Estimated maturity</span>
                        <strong>${formatMoney(maturity)}</strong>
                    </div>

                    <div class="result-stat">
                        <span>Deposit duration</span>
                        <strong>
                            ${Number(
                                item.tenure_months ||
                                document.getElementById("tenure").value
                            )} months
                        </strong>
                    </div>

                </div>

                <div class="verification ${
                    item.verification === "verified"
                        ? "verified"
                        : "unverified"
                }">
                    ${
                        item.verification === "verified"
                            ? "✓ DICGC Verified"
                            : "⚠ Verification Pending"
                    }
                </div>

                <p class="result-disclaimer">
                    This is a demonstration estimate, not a guaranteed return.
                    Verify current rates, eligibility and deposit terms with the bank.
                </p>

            </article>
        `;
    }).join("");

    resultsContainer.innerHTML = chartHTML + cards;
}

// Currency formatter

function formatMoney(value) {

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return "Not available";
    }

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2
    }).format(number);
}

// HTML safety helper

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

// FINOVA CHAT ASSISTANT

const chatToggle = document.getElementById("chat-toggle");
const chatWindow = document.getElementById("chat-window");
const chatClose = document.getElementById("chat-close");
const chatInput = document.getElementById("chat-input");
const chatSend = document.getElementById("chat-send");
const chatMessages = document.getElementById("chat-messages");
const chatLanguage = document.getElementById("chat-language-select");

if (
    chatToggle &&
    chatWindow &&
    chatClose &&
    chatInput &&
    chatSend &&
    chatMessages
) {

    chatToggle.addEventListener("click", () => {

        chatWindow.classList.toggle("active");

        if (chatWindow.classList.contains("active")) {
            chatInput.focus();
        }
    });

    chatClose.addEventListener("click", () => {
        chatWindow.classList.remove("active");
    });

    function addChatMessage(message, type) {

        const messageElement = document.createElement("div");

        messageElement.className =
            type === "user" ? "user-message" : "bot-message";

        messageElement.textContent = message;

        chatMessages.appendChild(messageElement);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        return messageElement;
    }

    async function sendChatMessage() {

        const message = chatInput.value.trim();

        if (!message) return;

        addChatMessage(message, "user");

        chatInput.value = "";
        chatSend.disabled = true;

        const typing = addChatMessage(
            "Finova is thinking...",
            "bot"
        );

        try {

            const response = await fetch("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    message: message,
                    language: chatLanguage ? chatLanguage.value : "English"
                })
            });

            const data = await response.json();

            typing.textContent = response.ok
                ? data.reply
                : (data.error || "Sorry, something went wrong.");

        } catch (error) {

            typing.textContent =
                "Unable to connect. Please check your server and try again.";

        } finally {

            chatSend.disabled = false;
            chatMessages.scrollTop = chatMessages.scrollHeight;
            chatInput.focus();
        }
    }

    chatSend.addEventListener("click", sendChatMessage);

    chatInput.addEventListener("keydown", event => {

        if (event.key === "Enter") {
            sendChatMessage();
        }
    });
}

// =====================================
// FINOVA GOLD RATE TRACKER
// =====================================

async function loadGoldRates() {
    const gold24 = document.getElementById("gold24");
    const gold22 = document.getElementById("gold22");
    const change24 = document.getElementById("change24");
    const change22 = document.getElementById("change22");
    const goldDate = document.getElementById("goldDate");

    try {
        const response = await fetch("/api/gold-rates");

        if (!response.ok) {
            throw new Error("Gold API unavailable");
        }

        const result = await response.json();

        if (!result.success || !result.data?.rates) {
            throw new Error("Invalid gold data");
        }

        const rates = result.data.rates;

        const rate24 = rates.find(item => item.karat === "24K");
        const rate22 = rates.find(item => item.karat === "22K");

        if (!rate24 || !rate22) {
            throw new Error("Gold rates not found");
        }

        gold24.textContent =
            "₹" + Number(rate24.perGram).toLocaleString("en-IN", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

        gold22.textContent =
            "₹" + Number(rate22.perGram).toLocaleString("en-IN", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

        function formatChange(change) {
            const value = Number(change);

            if (value > 0) return "▲ ₹" + value.toLocaleString("en-IN") + " per gram";
            if (value < 0) return "▼ ₹" + Math.abs(value).toLocaleString("en-IN") + " per gram";

            return "No change";
        }

        change24.textContent = formatChange(rate24.change);
        change22.textContent = formatChange(rate22.change);

        goldDate.textContent = result.data.date;

    } catch (error) {
        console.error("Gold tracker error:", error);

        gold24.textContent = "Unavailable";
        gold22.textContent = "Unavailable";
        change24.textContent = "Could not load rates";
        change22.textContent = "Could not load rates";
        goldDate.textContent = "Please try again later";
    }
}

loadGoldRates();
// =====================================
// FINOVA GOLD PRICE HISTORY CHART
// =====================================

async function loadGoldHistory() {
    const canvas = document.getElementById("goldHistoryChart");

    if (!canvas) return;

    if (typeof Chart === "undefined") {
        console.error("Chart.js did not load. Check the Chart.js CDN script in index.html.");
        return;
    }

    try {
        const response = await fetch("/api/gold-history");

        if (!response.ok) {
            throw new Error("Historical gold data unavailable");
        }

        const result = await response.json();

        if (
            !result.success ||
            !result.dates?.length ||
            !result["22k"]?.length ||
            !result["24k"]?.length
        ) {
            throw new Error("Invalid historical gold data");
        }
// Remove any existing Chart.js instance attached to this canvas.
// Chart.getChart() returns a real Chart instance or undefined.
const previousChart = Chart.getChart(canvas);

if (previousChart instanceof Chart) {
    previousChart.destroy();
}

        const labels = result.dates.map(date => {
            const parts = date.split("-");
            return `${parts[2]}/${parts[1]}`;
        });

       window.goldHistoryChart = new Chart(canvas, {
            type: "line",

            data: {
                labels: labels,

                datasets: [
                    {
                        label: "22K Gold",
                        data: result["22k"],
                        borderColor: "#39e58c",
                        backgroundColor: "rgba(57, 229, 140, 0.10)",
                        borderWidth: 3,
                        pointRadius: 3,
                        pointHoverRadius: 7,
                        pointBackgroundColor: "#39e58c",
                        tension: 0.35,
                        fill: true
                    },
                    {
                        label: "24K Gold",
                        data: result["24k"],
                        borderColor: "#d6b36a",
                        backgroundColor: "rgba(214, 179, 106, 0.08)",
                        borderWidth: 3,
                        pointRadius: 3,
                        pointHoverRadius: 7,
                        pointBackgroundColor: "#d6b36a",
                        tension: 0.35,
                        fill: false
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    intersect: false,
                    mode: "index"
                },

                plugins: {
                    legend: {
                        display: false
                    },

                    tooltip: {
                        backgroundColor: "#111713",
                        titleColor: "#ffffff",
                        bodyColor: "#eeeeee",
                        borderColor: "#39e58c",
                        borderWidth: 1,

                        callbacks: {
                            label: function(context) {
                                return context.dataset.label +
                                    ": ₹" +
                                    Number(context.parsed.y).toLocaleString("en-IN") +
                                    " / gram";
                            }
                        }
                    }
                },

                scales: {
                    x: {
                        grid: {
                            color: "rgba(255,255,255,0.06)"
                        },
                        ticks: {
                            color: "#a5afa8"
                        }
                    },

                    y: {
                        grid: {
                            color: "rgba(255,255,255,0.08)"
                        },
                        ticks: {
                            color: "#a5afa8",

                            callback: function(value) {
                                return "₹" +
                                    Number(value).toLocaleString("en-IN");
                            }
                        }
                    }
                }
            }
        });

    } catch (error) {
        console.error("Gold history error:", error);

        const chartCard = canvas.closest(".gold-chart-card");

        if (chartCard) {
            chartCard.innerHTML =
                "<p style='color:#ffffff;text-align:center;padding:40px'>" +
                "Historical gold prices are temporarily unavailable." +
                "</p>";
        }
    }
}

loadGoldHistory();
