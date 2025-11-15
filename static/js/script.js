let currentResults = null;

async function startScan() {
    const identifier = document.getElementById('identifier').value.trim();
    const scanType = document.getElementById('scanType').value;
    
    if (!identifier) {
        showError('Please enter a username or email address');
        return;
    }
    
    // Show loading, hide other sections
    document.getElementById('loading').classList.remove('hidden');
    document.getElementById('results').classList.add('hidden');
    document.getElementById('error').classList.add('hidden');
    
    try {
        const response = await fetch('/scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                identifier: identifier,
                type: scanType
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Scan failed');
        }
        
        currentResults = data;
        displayResults(data);
        
    } catch (error) {
        showError('Scan failed: ' + error.message);
    } finally {
        document.getElementById('loading').classList.add('hidden');
    }
}

function displayResults(results) {
  // Update summary with animation
  animateCounter('platformsChecked', results.summary.platforms_checked);
  animateCounter('platformsFound', results.summary.platforms_found);
  animateCounter('breachesFound', results.summary.breaches_found);

  // Display social media results
  const socialResults = document.getElementById("socialResults");
  socialResults.innerHTML = "";

  Object.entries(results.social_media).forEach(([platform, data]) => {
    const platformDiv = document.createElement("div");
    platformDiv.className = `platform-item ${
      data.found ? "found" : "not-found"
    } bg-slate-800/50 border rounded-xl p-4 transition-all hover:bg-slate-800 hover:border-blue-500/50`;

    let statusColor = data.found ? 'text-green-400' : 'text-gray-500';
    let statusIcon = data.found ? '✓' : '✗';
    
    let html = `
            <div class="flex items-center justify-between mb-2">
                <div class="platform-name text-lg font-semibold text-white">${
                  platform.charAt(0).toUpperCase() + platform.slice(1)
                }</div>
                <div class="platform-status ${statusColor} font-medium">${statusIcon} ${
                  data.found ? "Found" : "Not Found"
                }</div>
            </div>
        `;

    if (data.found && data.url) {
      html += `<div class="platform-url mt-2"><a href="${data.url}" target="_blank" class="text-blue-400 hover:text-blue-300 text-sm break-all transition-colors flex items-center gap-2">
        <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"></path>
        </svg>
        ${data.url}
      </a></div>`;
    }

    if (data.found && data.bio) {
      html += `<div class="platform-bio mt-3 text-gray-400 text-sm p-3 bg-slate-900/50 rounded-lg border border-slate-700">${data.bio}</div>`;
    }

    if (data.error) {
      html += `<div class="platform-error mt-2 text-red-400 text-xs bg-red-500/10 p-2 rounded border border-red-500/30">⚠ Error: ${data.error}</div>`;
    }

    platformDiv.innerHTML = html;
    socialResults.appendChild(platformDiv);
  });

  // Display breach results
  const breachResults = document.getElementById("breachResults");
  breachResults.innerHTML = "";

  if (results.breaches && results.breaches.length > 0) {
    results.breaches.forEach((breach) => {
      const breachDiv = document.createElement("div");
      breachDiv.className = "breach-item bg-red-500/10 border border-red-500/30 rounded-xl p-4 transition-all hover:bg-red-500/20 hover:border-red-500/50";
      breachDiv.innerHTML = `
                <div class="flex items-start gap-3">
                    <svg class="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
                    </svg>
                    <div class="breach-name text-white font-medium">${breach}</div>
                </div>
            `;
      breachResults.appendChild(breachDiv);
    });
  } else {
    breachResults.innerHTML = `
        <div class="platform-item found bg-green-500/10 border border-green-500/30 rounded-xl p-4">
            <div class="flex items-center gap-3">
                <svg class="w-5 h-5 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                </svg>
                <span class="text-green-400 font-medium">No known breaches found</span>
            </div>
        </div>
    `;
  }

  // Show results section
  document.getElementById("results").classList.remove("hidden");
}

// Animate counter numbers
function animateCounter(elementId, targetValue) {
  const element = document.getElementById(elementId);
  const duration = 1000;
  const steps = 30;
  const stepValue = targetValue / steps;
  let currentValue = 0;
  
  const timer = setInterval(() => {
    currentValue += stepValue;
    if (currentValue >= targetValue) {
      element.textContent = targetValue;
      clearInterval(timer);
    } else {
      element.textContent = Math.floor(currentValue);
    }
  }, duration / steps);
}

function showError(message) {
  document.getElementById("errorMessage").textContent = message;
  document.getElementById("error").classList.remove("hidden");
  document.getElementById("loading").classList.add("hidden");
}

async function exportReport(format) {
  if (!currentResults) {
    showError("No results to export");
    return;
  }

  try {
    let endpoint = "";
    let options = {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        identifier: currentResults.identifier,
        results: currentResults,
      }),
    };

    if (format === "pdf") {
      endpoint = "/export/pdf";
    } else if (format === "csv") {
      endpoint = "/export/csv";
    } else {
      // HTML export - client-side generation
      exportHTML();
      return;
    }

    const response = await fetch(endpoint, options);

    if (!response.ok) {
      // try to parse json error body if available
      let errText = 'Export failed';
      try {
        const errJson = await response.json();
        errText = errJson.error || JSON.stringify(errJson);
      } catch (e) {
        // fall back to status text
        errText = response.statusText || errText;
      }
      throw new Error(errText);
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.style.display = "none";
    a.href = url;

    // Extract filename from Content-Disposition header robustly
    const contentDisposition = response.headers.get("Content-Disposition") || response.headers.get('content-disposition');
    let filename = null;
    if (contentDisposition) {
      // filename could be after filename= or filename*=
      const fnMatch = /filename\*?=(?:UTF-8'')?"?([^";\n]*)"?/i.exec(contentDisposition);
      if (fnMatch && fnMatch[1]) {
        filename = fnMatch[1].trim();
      }
    }

    if (!filename) {
      // safe default
      filename = `UserRecon_Report_${currentResults.identifier || 'report'}_${Date.now()}.${format}`;
    }

    a.download = filename;
    document.body.appendChild(a);
    a.click();
    // cleanup
    setTimeout(() => {
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    }, 1000);
  } catch (error) {
    showError("Export failed: " + error.message);
  }
}

function exportHTML() {
  const htmlContent = `
        <!DOCTYPE html>
        <html>
        <head>
            <title>UserRecon Report - ${currentResults.identifier}</title>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body { 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
                    color: #e2e8f0;
                    padding: 40px 20px;
                    line-height: 1.6;
                }
                .container { max-width: 1000px; margin: 0 auto; }
                .header { 
                    background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
                    padding: 40px;
                    border-radius: 20px;
                    margin-bottom: 30px;
                    box-shadow: 0 20px 60px rgba(59, 130, 246, 0.3);
                }
                .header h1 { 
                    font-size: 2.5em;
                    margin-bottom: 15px;
                    color: white;
                }
                .header p { 
                    font-size: 1.1em;
                    opacity: 0.95;
                    color: white;
                }
                .summary { 
                    background: rgba(30, 41, 59, 0.6);
                    backdrop-filter: blur(10px);
                    padding: 30px;
                    border-radius: 20px;
                    margin: 30px 0;
                    border: 1px solid rgba(59, 130, 246, 0.2);
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                }
                .summary-item {
                    text-align: center;
                    padding: 20px;
                    background: rgba(15, 23, 42, 0.5);
                    border-radius: 15px;
                    border: 1px solid rgba(59, 130, 246, 0.1);
                }
                .summary-item .number {
                    font-size: 2.5em;
                    font-weight: bold;
                    color: #3b82f6;
                    margin-bottom: 10px;
                }
                .summary-item .label {
                    color: #94a3b8;
                    text-transform: uppercase;
                    font-size: 0.85em;
                    letter-spacing: 1px;
                }
                h2 { 
                    color: #3b82f6;
                    margin: 40px 0 20px;
                    font-size: 1.8em;
                    padding-bottom: 10px;
                    border-bottom: 2px solid rgba(59, 130, 246, 0.3);
                }
                .platform { 
                    margin: 15px 0;
                    padding: 20px;
                    background: rgba(30, 41, 59, 0.4);
                    border-radius: 15px;
                    border-left: 4px solid #3b82f6;
                    transition: all 0.3s ease;
                }
                .platform:hover {
                    background: rgba(30, 41, 59, 0.6);
                    transform: translateX(5px);
                }
                .platform.found { border-left-color: #10b981; }
                .platform.not-found { 
                    border-left-color: #6b7280;
                    opacity: 0.7;
                }
                .platform h3 {
                    color: #e2e8f0;
                    margin-bottom: 10px;
                    font-size: 1.3em;
                }
                .platform p {
                    margin: 8px 0;
                    color: #cbd5e1;
                }
                .platform strong {
                    color: #94a3b8;
                    font-weight: 600;
                }
                .platform a {
                    color: #60a5fa;
                    text-decoration: none;
                    word-break: break-all;
                }
                .platform a:hover {
                    color: #93c5fd;
                    text-decoration: underline;
                }
                .breach { 
                    margin: 15px 0;
                    padding: 20px;
                    background: rgba(239, 68, 68, 0.1);
                    border-left: 4px solid #ef4444;
                    border-radius: 15px;
                    backdrop-filter: blur(10px);
                }
                .breach p {
                    color: #fca5a5;
                    font-weight: 500;
                }
                .no-breach {
                    padding: 20px;
                    background: rgba(16, 185, 129, 0.1);
                    border-left: 4px solid #10b981;
                    border-radius: 15px;
                    color: #6ee7b7;
                }
                .footer {
                    margin-top: 50px;
                    padding-top: 30px;
                    border-top: 1px solid rgba(59, 130, 246, 0.2);
                    text-align: center;
                    color: #64748b;
                    font-size: 0.9em;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔍 UserRecon Investigation Report</h1>
                    <p><strong>Target:</strong> ${currentResults.identifier}</p>
                    <p><strong>Generated:</strong> ${new Date().toLocaleString()}</p>
                </div>
                
                <div class="summary">
                    <div class="summary-item">
                        <div class="number">${currentResults.summary.platforms_checked}</div>
                        <div class="label">Platforms Checked</div>
                    </div>
                    <div class="summary-item">
                        <div class="number">${currentResults.summary.platforms_found}</div>
                        <div class="label">Platforms Found</div>
                    </div>
                    <div class="summary-item">
                        <div class="number">${currentResults.summary.breaches_found}</div>
                        <div class="label">Breaches Found</div>
                    </div>
                </div>
                
                <h2>📱 Social Media Presence</h2>
                ${Object.entries(currentResults.social_media)
                  .map(
                    ([platform, data]) => `
                    <div class="platform ${data.found ? "found" : "not-found"}">
                        <h3>${platform.charAt(0).toUpperCase() + platform.slice(1)}</h3>
                        <p><strong>Status:</strong> ${data.found ? "✓ Found" : "✗ Not Found"}</p>
                        ${data.url ? `<p><strong>URL:</strong> <a href="${data.url}" target="_blank">${data.url}</a></p>` : ""}
                        ${data.bio ? `<p><strong>Bio:</strong> ${data.bio}</p>` : ""}
                    </div>
                `
                  )
                  .join("")}
                
                <h2>🚨 Data Breach Exposure</h2>
                ${
                  currentResults.breaches && currentResults.breaches.length > 0
                    ? currentResults.breaches
                        .map(
                          (breach) => `
                        <div class="breach">
                            <p>⚠ ${breach}</p>
                        </div>
                    `
                        )
                        .join("")
                    : '<div class="no-breach">✓ No known breaches found</div>'
                }
                
                <div class="footer">
                    <p>Generated by UserRecon - OSINT Identity Investigation Tool</p>
                </div>
            </div>
        </body>
        </html>
    `;

  const blob = new Blob([htmlContent], { type: "text/html" });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.style.display = "none";
  a.href = url;
  a.download = `UserRecon_Report_${
    currentResults.identifier
  }_${Date.now()}.html`;
  document.body.appendChild(a);
  a.click();
  window.URL.revokeObjectURL(url);
}

// Enter key support
document
  .getElementById("identifier")
  .addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
      startScan();
    }
  });