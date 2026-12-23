
"use strict";

/* =========================================================
   SECUREVAULT - DASHBOARD JAVASCRIPT
   Dashboard charts and visual analytics
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    /* -----------------------------------------
       1. CHECK CHART.JS AVAILABILITY
    ----------------------------------------- */

    if (typeof Chart === "undefined") {

        console.warn(
            "SecureVault: Chart.js is not loaded. Dashboard charts are disabled."
        );

        return;
    }


    /* -----------------------------------------
       2. GLOBAL CHART CONFIGURATION
    ----------------------------------------- */

    Chart.defaults.color = "#91a2bc";

    Chart.defaults.font.family =
        "'Segoe UI', Arial, sans-serif";

    Chart.defaults.plugins.legend.labels.usePointStyle = true;

    Chart.defaults.plugins.legend.labels.padding = 18;


    /* -----------------------------------------
       3. ASSET ACTIVITY CHART
    ----------------------------------------- */

    const assetCanvas = document.getElementById("dashboardAssetChart");

    if (assetCanvas) {

        const assetData = JSON.parse(
            assetCanvas.dataset.chartData || "{}"
        );

        new Chart(assetCanvas, {

            type: "doughnut",

            data: {

                labels: assetData.labels || [
                    "Active",
                    "Shared",
                    "Other"
                ],

                datasets: [{

                    data: assetData.values || [0, 0, 0],

                    backgroundColor: [
                        "#3987ff",
                        "#18c5b5",
                        "#f2b84b"
                    ],

                    borderWidth: 0,

                    hoverOffset: 8

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: true,

                cutout: "70%",

                plugins: {

                    legend: {
                        position: "bottom"
                    }

                }

            }

        });

    }


    /* -----------------------------------------
       4. SECURITY EVENTS CHART
    ----------------------------------------- */

    const securityCanvas = document.getElementById(
        "dashboardSecurityChart"
    );

    if (securityCanvas) {

        const securityData = JSON.parse(
            securityCanvas.dataset.chartData || "{}"
        );

        new Chart(securityCanvas, {

            type: "bar",

            data: {

                labels: securityData.labels || [
                    "Low",
                    "Medium",
                    "High",
                    "Critical"
                ],

                datasets: [{

                    label: "Security Events",

                    data: securityData.values || [0, 0, 0, 0],

                    backgroundColor: [
                        "#29c58b",
                        "#3987ff",
                        "#f2b84b",
                        "#f06b75"
                    ],

                    borderRadius: 6,

                    maxBarThickness: 45

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: true,

                scales: {

                    y: {

                        beginAtZero: true,

                        ticks: {
                            precision: 0
                        },

                        grid: {
                            color: "rgba(255,255,255,0.07)"
                        }

                    },

                    x: {

                        grid: {
                            display: false
                        }

                    }

                },

                plugins: {

                    legend: {
                        display: false
                    }

                }

            }

        });

    }


    /* -----------------------------------------
       5. BLOCKCHAIN TRANSACTION CHART
    ----------------------------------------- */

    const blockchainCanvas = document.getElementById(
        "dashboardBlockchainChart"
    );

    if (blockchainCanvas) {

        const blockchainData = JSON.parse(
            blockchainCanvas.dataset.chartData || "{}"
        );

        new Chart(blockchainCanvas, {

            type: "line",

            data: {

                labels: blockchainData.labels || [],

                datasets: [{

                    label: "Recorded Transactions",

                    data: blockchainData.values || [],

                    borderColor: "#18c5b5",

                    backgroundColor: "rgba(24,197,181,0.12)",

                    fill: true,

                    tension: 0.35,

                    pointRadius: 4

                }]

            },

            options: {

                responsive: true,

                scales: {

                    y: {
                        beginAtZero: true,

                        ticks: {
                            precision: 0
                        }
                    }

                }

            }

        });

    }


    /* -----------------------------------------
       6. DASHBOARD NUMBER ANIMATION
    ----------------------------------------- */

    const counters = document.querySelectorAll(
        "[data-counter]"
    );

    counters.forEach(function (counter) {

        const target = Number(counter.dataset.counter);

        if (!Number.isFinite(target) || target < 0) {
            return;
        }

        counter.textContent = target.toLocaleString();

    });


    /* -----------------------------------------
       7. CHART RESIZE SUPPORT
    ----------------------------------------- */

    window.addEventListener("resize", function () {

        Chart.instances &&
        Object.values(Chart.instances).forEach(function (chart) {

            chart.resize();

        });

    });


    /* -----------------------------------------
       8. INITIALIZATION
    ----------------------------------------- */

    console.info("SecureVault dashboard initialized.");

});
