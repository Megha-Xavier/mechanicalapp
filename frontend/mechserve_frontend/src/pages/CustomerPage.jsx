// import { useState, useEffect, useRef } from "react";
// import { useNavigate } from "react-router-dom";
// import { Room, RoomEvent, Track } from "livekit-client";

// // ── Styles ────────────────────────────────────────────────────────────────────
// const styles = {
//   body: {
//     minHeight: "100vh",
//     display: "flex",
//     flexDirection: "column",
//     alignItems: "center",
//     justifyContent: "center",
//     padding: "24px",
//     background: "#0f172a",
//   },
//   topbar: {
//     width: "100%",
//     maxWidth: "480px",
//     display: "flex",
//     justifyContent: "flex-end",
//     marginBottom: "20px",
//   },
//   btnDashboard: {
//     display: "flex",
//     alignItems: "center",
//     gap: "8px",
//     background: "rgba(99,102,241,0.15)",
//     color: "#a5b4fc",
//     border: "1px solid rgba(99,102,241,0.35)",
//     padding: "9px 20px",
//     borderRadius: "50px",
//     fontSize: "0.88rem",
//     fontWeight: 600,
//     cursor: "pointer",
//     textDecoration: "none",
//     transition: "all 0.2s",
//   },
//   card: {
//     background: "#1e293b",
//     borderRadius: "20px",
//     padding: "48px 40px",
//     width: "100%",
//     maxWidth: "480px",
//     textAlign: "center",
//     boxShadow: "0 25px 60px rgba(0,0,0,0.4)",
//   },
//   logo: { fontSize: "2.4rem", marginBottom: "8px" },
//   h1: {
//     fontSize: "1.6rem",
//     fontWeight: 700,
//     color: "#f8fafc",
//     marginBottom: "6px",
//   },
//   subtitle: { color: "#94a3b8", fontSize: "0.95rem", marginBottom: "36px" },
//   orbWrap: {
//     position: "relative",
//     width: "140px",
//     height: "140px",
//     margin: "0 auto 32px",
//   },
//   ring: {
//     position: "absolute",
//     inset: "-12px",
//     borderRadius: "50%",
//     border: "2px solid rgba(99,102,241,0.4)",
//     animation: "ring-pulse 2s ease-in-out infinite",
//   },
//   statusText: {
//     fontSize: "1.05rem",
//     fontWeight: 600,
//     color: "#cbd5e1",
//     marginBottom: "10px",
//   },
//   statusSub: {
//     fontSize: "0.85rem",
//     color: "#64748b",
//     marginBottom: "28px",
//     minHeight: "20px",
//   },
//   btnCall: {
//     display: "inline-block",
//     padding: "14px 36px",
//     borderRadius: "50px",
//     fontSize: "1rem",
//     fontWeight: 600,
//     cursor: "pointer",
//     border: "none",
//     background: "linear-gradient(135deg,#3b82f6,#6366f1)",
//     color: "white",
//     boxShadow: "0 4px 20px rgba(99,102,241,0.4)",
//     transition: "all 0.2s",
//   },
//   btnEnd: {
//     display: "inline-block",
//     padding: "14px 36px",
//     borderRadius: "50px",
//     fontSize: "1rem",
//     fontWeight: 600,
//     cursor: "pointer",
//     border: "none",
//     background: "linear-gradient(135deg,#ef4444,#dc2626)",
//     color: "white",
//     boxShadow: "0 4px 20px rgba(239,68,68,0.4)",
//     transition: "all 0.2s",
//   },
// };

// // Orb styles per state
// const orbStyles = {
//   idle: {
//     width: "140px",
//     height: "140px",
//     borderRadius: "50%",
//     background: "radial-gradient(circle at 35% 35%,#6366f1,#4338ca)",
//     boxShadow: "0 0 40px rgba(99,102,241,0.5)",
//     display: "flex",
//     alignItems: "center",
//     justifyContent: "center",
//     fontSize: "2.8rem",
//     cursor: "pointer",
//     transition: "transform 0.2s",
//     position: "relative",
//     zIndex: 1,
//   },
//   listening: {
//     width: "140px",
//     height: "140px",
//     borderRadius: "50%",
//     background: "radial-gradient(circle at 35% 35%,#10b981,#047857)",
//     boxShadow: "0 0 40px rgba(16,185,129,0.6)",
//     display: "flex",
//     alignItems: "center",
//     justifyContent: "center",
//     fontSize: "2.8rem",
//     cursor: "pointer",
//     transition: "transform 0.2s",
//     position: "relative",
//     zIndex: 1,
//     animation: "pulse 1.5s ease-in-out infinite",
//   },
//   speaking: {
//     width: "140px",
//     height: "140px",
//     borderRadius: "50%",
//     background: "radial-gradient(circle at 35% 35%,#f59e0b,#b45309)",
//     boxShadow: "0 0 40px rgba(245,158,11,0.6)",
//     display: "flex",
//     alignItems: "center",
//     justifyContent: "center",
//     fontSize: "2.8rem",
//     cursor: "pointer",
//     transition: "transform 0.2s",
//     position: "relative",
//     zIndex: 1,
//     animation: "pulse 0.8s ease-in-out infinite",
//   },
// };

// const hoursBadgeStyles = {
//   open: {
//     display: "inline-block",
//     marginTop: "28px",
//     padding: "8px 18px",
//     borderRadius: "20px",
//     fontSize: "0.8rem",
//     fontWeight: 600,
//     background: "rgba(16,185,129,0.15)",
//     color: "#34d399",
//     border: "1px solid rgba(16,185,129,0.3)",
//   },
//   closed: {
//     display: "inline-block",
//     marginTop: "28px",
//     padding: "8px 18px",
//     borderRadius: "20px",
//     fontSize: "0.8rem",
//     fontWeight: 600,
//     background: "rgba(239,68,68,0.12)",
//     color: "#f87171",
//     border: "1px solid rgba(239,68,68,0.25)",
//   },
// };

// // ── Component ─────────────────────────────────────────────────────────────────
// export default function CustomerPage() {
//   const navigate = useNavigate();
//   const roomRef = useRef(null);
//   const audioRef = useRef(null);

//   const [orbState, setOrbState] = useState("idle"); // idle | listening | speaking
//   const [statusText, setStatusText] = useState("Ready to connect");
//   const [statusSub, setStatusSub] = useState("Click the button below to start");
//   const [callActive, setCallActive] = useState(false);
//   const [connecting, setConnecting] = useState(false);
//   const [isOpen, setIsOpen] = useState(false);

//   // Business hours check
//   useEffect(() => {
//     const now = new Date();
//     const hour = now.getHours();
//     const day = now.getDay();
//     setIsOpen(day >= 1 && day <= 6 && hour >= 9 && hour < 10);
//   }, []);

//   const updateStatus = (text, sub, orb) => {
//     setStatusText(text);
//     setStatusSub(sub || "");
//     setOrbState(orb || "idle");
//   };

//   const startCall = async () => {
//     setConnecting(true);
//     updateStatus("Connecting...", "Setting up your call", "idle");

//     try {
//       const res = await fetch("/api/token", {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//       });
//       const { token, url } = await res.json();

//       const room = new Room({ adaptiveStream: true, dynacast: true });
//       roomRef.current = room;

//       // Agent audio
//       room.on(RoomEvent.TrackSubscribed, (track, _pub, participant) => {
//         if (track.kind === Track.Kind.Audio) {
//           track.attach(audioRef.current);
//           updateStatus("MechBot is speaking", participant.identity, "speaking");
//         }
//       });

//       room.on(RoomEvent.TrackUnsubscribed, (track) => track.detach());

//       room.on(RoomEvent.ParticipantConnected, () => {
//         updateStatus(
//           "Connected to MechBot",
//           "Speak now — MechBot is listening",
//           "listening",
//         );
//       });

//       room.on(RoomEvent.Disconnected, () => {
//         updateStatus("Call ended", "Thank you for calling MechServe!", "idle");
//         setCallActive(false);
//         setConnecting(false);
//         roomRef.current = null;
//       });

//       room.on(RoomEvent.ActiveSpeakersChanged, (speakers) => {
//         const agentSpeaking = speakers.some((s) => s.identity !== "customer");
//         const meSpeaking = speakers.some((s) => s.identity === "customer");
//         if (agentSpeaking) {
//           updateStatus("MechBot is speaking...", "Please wait", "speaking");
//         } else if (meSpeaking) {
//           updateStatus(
//             "Listening...",
//             "MechBot is listening to you",
//             "listening",
//           );
//         } else {
//           updateStatus("Connected", "Speak to MechBot", "idle");
//         }
//       });

//       await room.connect(url, token);
//       await room.localParticipant.setMicrophoneEnabled(true);

//       updateStatus("Connected!", "MechBot will greet you shortly", "listening");
//       setCallActive(true);
//       setConnecting(false);
//     } catch (err) {
//       console.error(err);
//       updateStatus("Connection failed", err.message, "idle");
//       setConnecting(false);
//     }
//   };

//   const endCall = async () => {
//     if (roomRef.current) {
//       await roomRef.current.disconnect();
//       roomRef.current = null;
//     }
//     updateStatus("Call ended", "Thank you for calling MechServe!", "idle");
//     setCallActive(false);
//     setConnecting(false);
//   };

//   return (
//     <div style={styles.body}>
//       {/* Top bar */}
//       <div style={styles.topbar}>
//         <button
//           style={styles.btnDashboard}
//           onClick={() => navigate("/dashboard")}
//         >
//           📋 Staff Dashboard
//         </button>
//       </div>

//       {/* Card */}
//       <div style={styles.card}>
//         <div style={styles.logo}>🔧</div>
//         <h1 style={styles.h1}>MechServe Auto Care</h1>
//         <p style={styles.subtitle}>24/7 After-Hours Booking Assistant</p>

//         {/* Orb */}
//         <div style={styles.orbWrap}>
//           <div style={orbStyles[orbState]}>🎙️</div>
//           <div style={styles.ring} />
//         </div>

//         <p style={styles.statusText}>{statusText}</p>
//         <p style={styles.statusSub}>{statusSub}</p>

//         {/* Buttons */}
//         {!callActive ? (
//           <button
//             style={{
//               ...styles.btnCall,
//               opacity: connecting ? 0.5 : 1,
//               cursor: connecting ? "not-allowed" : "pointer",
//             }}
//             onClick={startCall}
//             disabled={connecting}
//           >
//             📞 Start Call
//           </button>
//         ) : (
//           <button style={styles.btnEnd} onClick={endCall}>
//             📵 End Call
//           </button>
//         )}

//         {/* Hours badge */}
//         <div style={isOpen ? hoursBadgeStyles.open : hoursBadgeStyles.closed}>
//           {isOpen
//             ? "🟢 Service team is available now"
//             : "🔴 Closed — MechBot will book your appointment"}
//         </div>
//       </div>

//       <audio ref={audioRef} autoPlay style={{ display: "none" }} />
//     </div>
//   );
// }
import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { Room, RoomEvent, Track } from "livekit-client";

// ── Styles ────────────────────────────────────────────────────────────────────
const styles = {
  page: {
    background: "#0f172a",
    minHeight: "100vh",
  },

  // Header
  header: {
    background: "#1e293b",
    padding: "18px 32px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    borderBottom: "1px solid #334155",
    position: "sticky",
    top: 0,
    zIndex: 10,
  },

  logoHeader: {
    fontSize: "1.5rem",
    fontWeight: 700,
    color: "#f8fafc",
  },

  logoSpan: {
    color: "#3b82f6",
  },

  headerRight: {
    display: "flex",
    alignItems: "center",
    gap: "16px",
  },

  liveBadge: {
    display: "flex",
    alignItems: "center",
    gap: "6px",
    background: "rgba(16,185,129,0.15)",
    border: "1px solid rgba(16,185,129,0.3)",
    color: "#34d399",
    padding: "6px 14px",
    borderRadius: "20px",
    fontSize: "0.8rem",
    fontWeight: 600,
  },

  dot: {
    width: "8px",
    height: "8px",
    background: "#34d399",
    borderRadius: "50%",
    animation: "blink 1.5s ease-in-out infinite",
  },

  btnDashboard: {
    background: "rgba(99,102,241,0.15)",
    color: "#a5b4fc",
    border: "1px solid rgba(99,102,241,0.35)",
    padding: "8px 18px",
    borderRadius: "8px",
    cursor: "pointer",
    fontSize: "0.85rem",
    fontWeight: 600,
  },
  btnHome: {
    background: "rgba(99,102,241,0.15)",
    color: "#a5b4fc",
    border: "1px solid rgba(99,102,241,0.35)",
    padding: "8px 18px",
    borderRadius: "8px",
    cursor: "pointer",
    fontSize: "0.85rem",
    fontWeight: 600,
  },
  // Body
  body: {
    minHeight: "calc(100vh - 80px)",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    padding: "24px",
  },

  card: {
    background: "#1e293b",
    borderRadius: "20px",
    padding: "48px 40px",
    width: "100%",
    maxWidth: "480px",
    textAlign: "center",
    boxShadow: "0 25px 60px rgba(0,0,0,0.4)",
  },

  logo: {
    fontSize: "2.4rem",
    marginBottom: "8px",
  },

  h1: {
    fontSize: "1.6rem",
    fontWeight: 700,
    color: "#f8fafc",
    marginBottom: "6px",
  },

  subtitle: {
    color: "#94a3b8",
    fontSize: "0.95rem",
    marginBottom: "36px",
  },

  orbWrap: {
    position: "relative",
    width: "140px",
    height: "140px",
    margin: "0 auto 32px",
  },

  ring: {
    position: "absolute",
    inset: "-12px",
    borderRadius: "50%",
    border: "2px solid rgba(99,102,241,0.4)",
    animation: "ring-pulse 2s ease-in-out infinite",
  },

  statusText: {
    fontSize: "1.05rem",
    fontWeight: 600,
    color: "#cbd5e1",
    marginBottom: "10px",
  },

  statusSub: {
    fontSize: "0.85rem",
    color: "#64748b",
    marginBottom: "28px",
    minHeight: "20px",
  },

  btnCall: {
    display: "inline-block",
    padding: "14px 36px",
    borderRadius: "50px",
    fontSize: "1rem",
    fontWeight: 600,
    cursor: "pointer",
    border: "none",
    background: "linear-gradient(135deg,#3b82f6,#6366f1)",
    color: "white",
    boxShadow: "0 4px 20px rgba(99,102,241,0.4)",
    transition: "all 0.2s",
  },

  btnEnd: {
    display: "inline-block",
    padding: "14px 36px",
    borderRadius: "50px",
    fontSize: "1rem",
    fontWeight: 600,
    cursor: "pointer",
    border: "none",
    background: "linear-gradient(135deg,#ef4444,#dc2626)",
    color: "white",
    boxShadow: "0 4px 20px rgba(239,68,68,0.4)",
    transition: "all 0.2s",
  },
};

// Orb styles
const orbStyles = {
  idle: {
    width: "140px",
    height: "140px",
    borderRadius: "50%",
    background: "radial-gradient(circle at 35% 35%,#6366f1,#4338ca)",
    boxShadow: "0 0 40px rgba(99,102,241,0.5)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontSize: "2.8rem",
    cursor: "pointer",
    transition: "transform 0.2s",
    position: "relative",
    zIndex: 1,
  },

  listening: {
    width: "140px",
    height: "140px",
    borderRadius: "50%",
    background: "radial-gradient(circle at 35% 35%,#10b981,#047857)",
    boxShadow: "0 0 40px rgba(16,185,129,0.6)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontSize: "2.8rem",
    cursor: "pointer",
    transition: "transform 0.2s",
    position: "relative",
    zIndex: 1,
    animation: "pulse 1.5s ease-in-out infinite",
  },

  speaking: {
    width: "140px",
    height: "140px",
    borderRadius: "50%",
    background: "radial-gradient(circle at 35% 35%,#f59e0b,#b45309)",
    boxShadow: "0 0 40px rgba(245,158,11,0.6)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontSize: "2.8rem",
    cursor: "pointer",
    transition: "transform 0.2s",
    position: "relative",
    zIndex: 1,
    animation: "pulse 0.8s ease-in-out infinite",
  },
};

const hoursBadgeStyles = {
  open: {
    display: "inline-block",
    marginTop: "28px",
    padding: "8px 18px",
    borderRadius: "20px",
    fontSize: "0.8rem",
    fontWeight: 600,
    background: "rgba(16,185,129,0.15)",
    color: "#34d399",
    border: "1px solid rgba(16,185,129,0.3)",
  },

  closed: {
    display: "inline-block",
    marginTop: "28px",
    padding: "8px 18px",
    borderRadius: "20px",
    fontSize: "0.8rem",
    fontWeight: 600,
    background: "rgba(239,68,68,0.12)",
    color: "#f87171",
    border: "1px solid rgba(239,68,68,0.25)",
  },
};

// ── Component ─────────────────────────────────────────────────────────────────
export default function CustomerPage() {
  const navigate = useNavigate();

  const roomRef = useRef(null);
  const audioRef = useRef(null);

  const [orbState, setOrbState] = useState("idle");
  const [statusText, setStatusText] = useState("Ready to connect");
  const [statusSub, setStatusSub] = useState("Click the button below to start");

  const [callActive, setCallActive] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const [isOpen, setIsOpen] = useState(false);

  // Business hours
  useEffect(() => {
    const now = new Date();
    const hour = now.getHours();
    const day = now.getDay();

    setIsOpen(day >= 1 && day <= 6 && hour >= 9 && hour < 18);
  }, []);

  const updateStatus = (text, sub, orb) => {
    setStatusText(text);
    setStatusSub(sub || "");
    setOrbState(orb || "idle");
  };

  const startCall = async () => {
    setConnecting(true);

    updateStatus("Connecting...", "Setting up your call", "idle");

    try {
      const res = await fetch("/api/token", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      });

      const { token, url } = await res.json();

      const room = new Room({
        adaptiveStream: true,
        dynacast: true,
      });

      roomRef.current = room;

      // Agent audio
      room.on(RoomEvent.TrackSubscribed, (track, _pub, participant) => {
        if (track.kind === Track.Kind.Audio) {
          track.attach(audioRef.current);

          updateStatus("MechBot is speaking", participant.identity, "speaking");
        }
      });

      room.on(RoomEvent.TrackUnsubscribed, (track) => {
        track.detach();
      });

      room.on(RoomEvent.ParticipantConnected, () => {
        updateStatus(
          "Connected to MechBot",
          "Speak now — MechBot is listening",
          "listening",
        );
      });

      room.on(RoomEvent.Disconnected, () => {
        updateStatus("Call ended", "Thank you for calling MechServe!", "idle");

        setCallActive(false);
        setConnecting(false);
        roomRef.current = null;
      });

      room.on(RoomEvent.ActiveSpeakersChanged, (speakers) => {
        const agentSpeaking = speakers.some((s) => s.identity !== "customer");

        const meSpeaking = speakers.some((s) => s.identity === "customer");

        if (agentSpeaking) {
          updateStatus("MechBot is speaking...", "Please wait", "speaking");
        } else if (meSpeaking) {
          updateStatus(
            "Listening...",
            "MechBot is listening to you",
            "listening",
          );
        } else {
          updateStatus("Connected", "Speak to MechBot", "idle");
        }
      });

      await room.connect(url, token);

      await room.localParticipant.setMicrophoneEnabled(true);

      updateStatus("Connected!", "MechBot will greet you shortly", "listening");

      setCallActive(true);
      setConnecting(false);
    } catch (err) {
      console.error(err);

      updateStatus("Connection failed", err.message, "idle");

      setConnecting(false);
    }
  };

  const endCall = async () => {
    if (roomRef.current) {
      await roomRef.current.disconnect();
      roomRef.current = null;
    }

    updateStatus("Call ended", "Thank you for calling MechServe!", "idle");

    setCallActive(false);
    setConnecting(false);
  };

  return (
    <div style={styles.page}>
      {/* Header */}
      <header style={styles.header}>
        <div style={styles.logoHeader}>
          🔧 Mech<span style={styles.logoSpan}>Serve</span> Dashboard
        </div>

        <div style={styles.headerRight}>
          <div style={styles.liveBadge}>
            <div style={styles.dot} /> Live
          </div>
          <button style={styles.btnDashboard}>🏠 Home</button>
          {/* <button
            style={s.btnRefresh}
            onClick={() => {
              load();
              loadSlots();
            }}
          >
            ↻ Refresh
          </button> */}
          <button
            style={styles.btnDashboard}
            onClick={() => navigate("/dashboard")}
          >
            📋 Staff Dashboard
          </button>
        </div>
      </header>

      {/* Body */}
      <div style={styles.body}>
        {/* Card */}
        <div style={styles.card}>
          <div style={styles.logo}>🔧</div>

          <h1 style={styles.h1}>MechServe Auto Care</h1>

          <p style={styles.subtitle}>24/7 After-Hours Booking Assistant</p>

          {/* Orb */}
          <div style={styles.orbWrap}>
            <div style={orbStyles[orbState]}>🎙️</div>
            <div style={styles.ring} />
          </div>

          <p style={styles.statusText}>{statusText}</p>

          <p style={styles.statusSub}>{statusSub}</p>

          {/* Buttons */}
          {!callActive ? (
            <button
              style={{
                ...styles.btnCall,
                opacity: connecting ? 0.5 : 1,
                cursor: connecting ? "not-allowed" : "pointer",
              }}
              onClick={startCall}
              disabled={connecting}
            >
              📞 Start Call
            </button>
          ) : (
            <button style={styles.btnEnd} onClick={endCall}>
              📵 End Call
            </button>
          )}

          {/* Hours badge */}
          {/* <div style={isOpen ? hoursBadgeStyles.open : hoursBadgeStyles.closed}>
            {isOpen
              ? "🟢 Service team is available now"
              : "🔴 Closed — MechBot will book your appointment"}
          </div> */}
          <div style={isOpen ? hoursBadgeStyles.open : hoursBadgeStyles.open}>
            {isOpen
              ? "🟢 MechBot will book your appointment"
              : "🟢 Closed — MechBot will book your appointment"}
          </div>
        </div>

        <audio ref={audioRef} autoPlay style={{ display: "none" }} />
      </div>
    </div>
  );
}
