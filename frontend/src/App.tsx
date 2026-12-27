import React, { useState, useEffect, useRef } from "react";
import "./App.css";

const navigationLabels = [
  "Overview",
  "AI Assistant",
  "Device Center",
  "Memory",
  "Files",
  "System Monitor",
  "Settings",
];

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [darkMode, setDarkMode] = useState(true);
  const chatMessagesRef = useRef<HTMLDivElement>(null);

  const handlePageChange = (page: string) => {
    setActivePage(page);
  };

  useEffect(() => {
    if (chatMessagesRef.current) {
      chatMessagesRef.current.scrollTop = chatMessagesRef.current.scrollHeight;
    }
  }, [activePage]);

  const header = (
    <header
      style={{
        backgroundColor: "#262626",
        color: "#e8eaed",
        padding: "1rem 1.5rem",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        borderBottom: "1px solid #3f3f46",
      }}
    >
      <h1
        style={{
          fontSize: "1.25rem",
          fontWeight: 600,
          margin: 0,
        }}
      >
        PERSONAL AI OS
      </h1>
      <button
        onClick={() => setDarkMode(!darkMode)}
        style={{
          background: "none",
          border: "1px solid #48484a",
          color: "#d1d4d7",
          padding: "0.5rem 1rem",
          borderRadius: "6px",
          cursor: "pointer",
          fontSize: "0.875rem",
        }}
      >
        {darkMode ? "Light" : "Dark"}
      </button>
    </header>
  );

  const nav = (
    <nav
      style={{
        backgroundColor: "#1e1e20",
        padding: "0.5rem",
        borderBottom: "1px solid #3f3f46",
      }}
    >
      <ul
        style={{
          display: "flex",
          gap: "2rem",
          margin: 0,
          padding: 0,
          listStyle: "none",
        }}
      >
        {navigationLabels.map((label) => (
          <li
            key={label}
            style={{
              cursor: activePage === label ? "default" : "pointer",
              fontSize: "0.875rem",
              color: activePage === label ? "#e8eaed" : "#8b9098",
              padding: "0.5rem 0",
              borderBottom: activePage === label ? "2px solid #ff794a" : "none",
            }}
            onClick={() => handlePageChange(label)}
          >
            {label}
          </li>
        ))}
      </ul>
    </nav>
  );

  const pageContent: React.ReactNode = {
    Overview: (
      <div
        style={{
          marginTop: "2rem",
          minHeight: "300px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>Overview</h2>
        <div style={{ display: "grid", gap: "1rem", gridTemplateColumns: "1fr 1fr" }}>
          <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
            <h3>AI Model</h3>
            <p>Nemotron 3.5 Lightning 30B A3B (cloud)</p>
            <p>Fallback: Ollama qwen2.5:3b (local)</p>
          </div>
          <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
            <h3>System Status</h3>
            <p>Online — all systems nominal</p>
          </div>
          <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
            <h3>OPPO Connection</h3>
            <p>USB connected — A37fw detected</p>
          </div>
          <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
            <h3>ESP32 Status</h3>
            <p>Serial port pending (permission required)</p>
          </div>
        </div>
      </div>
    ),

    "AI Assistant": (
      <div
        style={{
          marginTop: "2rem",
          maxWidth: "800px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>AI Assistant</h2>
        <div
          style={{
            background: "#2d2d37",
            borderRadius: "8px",
            padding: "1.5rem",
            minHeight: "300px",
            display: "flex",
            flexDirection: "column",
          }}
        >
          <div
            ref={chatMessagesRef}
            style={{
              flex: 1,
              overflowY: "auto",
              paddingRight: "1rem",
            }}
          >
            {[
              "Ready — Ask me anything...",
            ].map((msg, i) => (
              <div
                key={i}
                style={{
                  marginBottom: "0.75rem",
                  padding: "0.5rem 0.75rem",
                  background: "#3f3f46",
                  borderRadius: "8px",
                  maxWidth: "90%",
                }}
              >
                {msg}
              </div>
            ))}
          </div>
        </div>
        <div
          style={{
            padding: "0.75rem 1rem",
            background: "#3a3a3c",
            borderTop: "1px solid #48484a",
            display: "flex",
            gap: "0.75rem",
          }}
        >
          <input
            type="text"
            style={{
              flex: 1,
              background: "#3f3f46",
              border: "none",
              borderRadius: "6px",
              padding: "0.5rem 0.75rem",
              color: "#e8eaed",
              fontSize: "0.875rem",
              outline: "none",
            }}
            placeholder="Type a message..."
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                const inputEl = e.target as HTMLInputElement;
                const text = inputEl.value.trim();
                if (text) {
                  // Add user message
                  const messagesDiv = chatMessagesRef.current!;
                  const userMsg = document.createElement("div");
                  userMsg.style.marginBottom = "0.75rem";
                  userMsg.style.maxWidth = "90%";
                  userMsg.style.padding = "0.5rem 0.75rem";
                  userMsg.style.background = "#0f9d58";
                  userMsg.style.color = "white";
                  userMsg.style.borderRadius = "8px";
                  userMsg.style.marginLeft = "auto";
                  userMsg.style.marginRight = "0";
                  userMsg.textContent = "You: " + text;
                  messagesDiv.appendChild(userMsg);

                  // Add AI response after timeout
                  setTimeout(() => {
                    const botMsg = document.createElement("div");
                    botMsg.style.marginBottom = "0.75rem";
                    botMsg.style.maxWidth = "90%";
                    botMsg.style.padding = "0.5rem 0.75rem";
                    botMsg.style.background = "#585a5c";
                    botMsg.style.color = "white";
                    botMsg.style.borderRadius = "8px";
                    botMsg.textContent = "AI: I received your message: " + text;
                    messagesDiv.appendChild(botMsg);
                    messagesDiv.scrollTop = messagesDiv.scrollHeight;
                  }, 500);

                  inputEl.value = "";
                }
              }
            }}
          />
          <button
            onClick={() => {
              const inputEl = document.querySelector(
                'input[type="text"]'
              ) as HTMLInputElement;
              if (inputEl?.value?.trim()) {
                const event = new MouseEvent("click", {
                  bubbles: true,
                });
                inputEl.dispatchEvent(event);
              }
            }}
            style={{
              background: "#ff794a",
              border: "none",
              borderRadius: "6px",
              color: "white",
              padding: "0 1.25rem",
              fontSize: "0.875rem",
              cursor: "pointer",
            }}
          >
            Send
          </button>
        </div>
      </div>
    ),

    "Device Center": (
      <div
        style={{
          marginTop: "2rem",
          maxWidth: "800px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>Device Center</h2>
        <div style={{ display: "grid", gap: "1.5rem", gridTemplateColumns: "1fr 1fr 1fr" }}>
          {/* Laptop Card */}
          <div
            style={{
              background: "#2d2d37",
              borderRadius: "8px",
              padding: "1rem",
            }}
          >
            <h3>Laptop</h3>
            <p>Connected — Fedora Linux 45</p>
            <p>CPU: Intel i7-8550U</p>
            <p>RAM: 8 GB ( ~4.0 GB used )</p>
            <p>Storage: 439 GB free / 475 GB</p>
          </div>

          {/* OPPO Card */}
          <div
            style={{
              background: "#2d2d37",
              borderRadius: "8px",
              padding: "1rem",
            }}
          >
            <h3>OPPO A37fw</h3>
            <p>USB Connected</p>
            <p>Android 5.1.1 (API 22)</p>
            <p>Resolution: 720 × 1280</p>
          </div>

          {/* ESP32 Card */}
          <div
            style={{
              background: "#2d2d37",
              borderRadius: "8px",
              padding: "1rem",
            }}
          >
            <h3>ESP32</h3>
            <p>Serial: /dev/ttyUSB0</p>
            <p>Status: Pending permissions</p>
            <p>Chip: CP210x UART</p>
          </div>
        </div>
      </div>
    ),

    Memory: (
      <div
        style={{
          marginTop: "2rem",
          maxWidth: "800px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>Memory</h2>
        <div style={{ display: "grid", gap: "1rem", gridTemplateColumns: "1fr 1fr" }}>
          <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
            <h4>Save Memory</h4>
            <input
              type="text"
              id="mem-key"
              style={{
                width: "100%",
                background: "#3f3f46",
                border: "none",
                borderRadius: "6px",
                padding: "0.5rem",
                color: "#e8eaed",
                marginBottom: "0.5rem",
              }}
              placeholder="Memory key"
            />
            <input
              type="text"
              id="mem-value"
              style={{
                width: "100%",
                background: "#3f3f46",
                border: "none",
                borderRadius: "6px",
                padding: "0.5rem",
                color: "#e8eaed",
                marginBottom: "0.5rem",
              }}
              placeholder="Memory value"
            />
            <button
              onClick={() => {
                const key = (
                  document.getElementById("mem-key") as HTMLInputElement
                ).value;
                const value = (
                  document.getElementById("mem-value") as HTMLInputElement
                ).value;
                if (key && value) {
                  alert(`Memory saved: ${key} = ${value}`);
                }
              }}
              style={{
                background: "#ff794a",
                border: "none",
                color: "white",
                padding: "0.5rem 1rem",
                borderRadius: "6px",
                cursor: "pointer",
                width: "100%",
                marginTop: "0.5rem",
              }}
            >
              Save
            </button>
          </div>
          <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
            <h4>Search Memories</h4>
            <input
              type="text"
              id="search-key"
              style={{
                width: "100%",
                background: "#3f3f46",
                border: "none",
                borderRadius: "6px",
                padding: "0.5rem",
                color: "#e8eaed",
                marginBottom: "0.5rem",
              }}
              placeholder="Search..."
            />
          </div>
        </div>
      </div>
    ),

    Files: (
      <div
        style={{
          marginTop: "2rem",
          maxWidth: "800px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>Files</h2>
        <p style={{ color: "#8b9098" }}>
          File indexing and search coming in Release 2. Currently showing project structure.
        </p>
        <div style={{ background: "#2d2d37", padding: "1rem", borderRadius: "8px" }}>
          <h3>Project Directories</h3>
          <ul style={{ margin: 0, padding: "0.5rem 1rem" }}>
            <li style={{ marginBottom: "0.5rem" }}>
              ~/Projects/ — Project work directory
            </li>
            <li style={{ marginBottom: "0.5rem" }}>
              ~/opencode-monitor/ — Monitoring dashboard
            </li>
            <li style={{ marginBottom: "0.5rem" }}>
              ~/Projects/aider-workbench/ — AI workbench
            </li>
            <li style={{ marginBottom: "0.5rem" }}>
              ~/groww-ai-trader/ — Trading AI project
            </li>
            <li style={{ marginBottom: "0.5rem" }}>
              ~/openwisp-controller/ — OpenWISP controller
            </li>
          </ul>
        </div>
      </div>
    ),

    "System Monitor": (
      <div
        style={{
          marginTop: "2rem",
          maxWidth: "800px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>System Monitor</h2>
        <div style={{ background: "#2d2d37", borderRadius: "8px", padding: "1rem", marginBottom: "1rem" }}>
          <h3>CPU Usage</h3>
          <div id="cpu-bar" style={{ width: "0%", height: "8px", background: "#3f3f46", borderRadius: "4px", transition: "width 0.5s" }}>
          </div>
          <span id="cpu-percent">0%</span>
        </div>
        <div style={{ background: "#2d2d37", borderRadius: "8x", padding: "1rem", marginBottom: "1rem" }}>
          <h3>RAM Usage</h3>
          <div id="ram-bar" style={{ width: "47.9%", height: "8px", background: "#3f3f46", borderRadius: "4px", transition: "width 0.5s" }}>
          </div>
          <span id="ram-percent">47.9%</span>
        </div>
        <div style={{ background: "#2d2d37", borderRadius: "8px", padding: "1rem" }}>
          <h3>Disk Usage</h3>
          <p>439 GB free / 475 GB total (9.2% used)</p>
        </div>
      </div>
    ),

    Settings: (
      <div
        style={{
          marginTop: "2rem",
          maxWidth: "800px",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem" }}>Settings</h2>
        <div style={{ background: "#2d2d37", borderRadius: "8px", padding: "1rem" }}>
          <h3>AI Model Configuration</h3>
          <p>Primary: Nemotron 3.5 Lightning 30B A3B (cloud)</p>
          <p>Fallback: Ollama qwen2.5:3b (local)</p>
          <p>NVIDIA API: check server logs</p>
          <hr />
          <h3>Device Settings</h3>
          <p>ESP32 port: /dev/ttyUSB0</p>
          <p>ESP32 baudrate: 115200</p>
          <p>OPPO ADB transport: usb</p>
          <hr />
          <h3>Security</h3>
          <p>CSRF protection: Enabled</p>
          <p>localhost-only binding: Enabled</p>
          <p>Session management: Active</p>
        </div>
      </div>
    ),
  }[activePage];

  return (
    <div
      className="app"
      style={{
        backgroundColor: darkMode ? "#18181b" : "#ffffff",
        minHeight: "100vh",
        color: "#ffffff",
      }}
    >
      {header}
      {nav}
      <main
        className="content"
        style={{
          padding: "1.5rem",
          minHeight: "60vh",
          overflowY: "auto",
        }}
      >
        {pageContent}
      </main>
    </div>
  );
}

export default App;