import { useId } from "react";

/**
 * ThreatLens brand logo — aperture-shield mark + two-tone wordmark.
 *
 * Props:
 *   size        number   mark size in px                (default 44)
 *   animated    boolean  splash-style boot animation    (default false)
 *   showWordmark boolean  render "ThreatLens" text       (default true)
 *   layout      string   "horizontal" | "vertical"      (default "horizontal")
 *   tagline     string   optional line under wordmark   (default null)
 *
 * Usage:
 *   Navbar:  <ThreatLensLogo size={36} />
 *   Splash:  <ThreatLensLogo size={240} animated layout="vertical"
 *                            tagline="AI-powered threat detection" />
 */

const CYAN = "#38bdf8";
const CYAN_BRIGHT = "#22d3ee";
const SHIELD_FILL = "#10233a";
const WORD_LIGHT = "#eaf1f8";
const MUTED = "#6b8199";

export default function ThreatLensLogo({
  size = 44,
  animated = false,
  showWordmark = true,
  layout = "horizontal",
  tagline = null,
}) {
  const uid = useId().replace(/:/g, "");
  const vertical = layout === "vertical";

  const wrap = {
    display: "flex",
    flexDirection: vertical ? "column" : "row",
    alignItems: "center",
    justifyContent: "center",
    gap: vertical ? "0.4rem" : "0.6rem",
    userSelect: "none",
  };

  const wordStyle = {
    fontFamily: "inherit",
    fontWeight: 500,
    fontSize: `${Math.round(size * 0.42)}px`,
    letterSpacing: "0.5px",
    lineHeight: 1.1,
    ...(animated
      ? { opacity: 0, animation: `tlIn-${uid} .7s ease .95s forwards` }
      : {}),
  };

  const ulineStyle = {
    height: "2px",
    width: 0,
    background: CYAN,
    borderRadius: "2px",
    marginTop: "5px",
    boxShadow: `0 0 8px ${CYAN}`,
    ...(animated
      ? { animation: `tlScan-${uid} 1s ease 1.25s forwards` }
      : { display: "none" }),
  };

  const tagStyle = {
    fontFamily: "inherit",
    fontSize: `${Math.max(11, Math.round(size * 0.055))}px`,
    letterSpacing: "2px",
    color: MUTED,
    textTransform: "uppercase",
    marginTop: "10px",
    ...(animated
      ? { opacity: 0, animation: `tlIn-${uid} .7s ease 1.5s forwards` }
      : {}),
  };

  return (
    <div style={wrap} aria-label="ThreatLens">
      {animated && (
        <style>{`
          @keyframes tlIn-${uid}{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
          @keyframes tlScan-${uid}{from{width:0}to{width:${Math.round(size * 0.9)}px}}
        `}</style>
      )}

      <svg
        width={size}
        height={size}
        viewBox="0 0 300 300"
        role="img"
        style={
          animated
            ? { filter: `drop-shadow(0 0 5px rgba(56,189,248,.55))` }
            : undefined
        }
      >
        <title>ThreatLens</title>

        {animated && (
          <circle cx="150" cy="150" r="46" fill="none" stroke={CYAN_BRIGHT} strokeWidth="1.5">
            <animate attributeName="r" values="44;52;44" dur="2.6s" repeatCount="indefinite" />
            <animate attributeName="opacity" values="0.55;0;0.55" dur="2.6s" repeatCount="indefinite" />
          </circle>
        )}

        <path
          d="M95,98 Q95,92 101,92 L199,92 Q205,92 205,98 L205,168 Q205,220 150,246 Q95,220 95,168 Z"
          fill={SHIELD_FILL}
          stroke={CYAN}
          strokeWidth="2.5"
          {...(animated
            ? { pathLength: 100, strokeDasharray: 100, strokeDashoffset: 100 }
            : {})}
        >
          {animated && (
            <animate attributeName="stroke-dashoffset" from="100" to="0" dur="1.3s" fill="freeze" />
          )}
        </path>

        <circle cx="150" cy="150" r="40" fill="none" stroke={CYAN_BRIGHT} strokeWidth="1.5" opacity="0.85" />

        {animated && (
          <g>
            <path d="M150,150 L190,150 A40,40 0 0 0 182.8,127.1 Z" fill={CYAN} opacity="0.28" />
            <line x1="150" y1="150" x2="190" y2="150" stroke="#7dd3fc" strokeWidth="1.5" opacity="0.9" />
            <animateTransform attributeName="transform" type="rotate" from="0 150 150" to="360 150 150" dur="3.4s" repeatCount="indefinite" />
          </g>
        )}

        <g opacity="0.95">
          <path d="M178,150 L164,174.25 L136,174.25 L122,150 L136,125.75 L164,125.75 Z" fill="none" stroke={CYAN} strokeWidth="1.5" />
          <line x1="178" y1="150" x2="159.5" y2="144.5" stroke={CYAN_BRIGHT} strokeWidth="1.5" strokeLinecap="round" />
          <line x1="164" y1="174.25" x2="159.5" y2="155.5" stroke={CYAN_BRIGHT} strokeWidth="1.5" strokeLinecap="round" />
          <line x1="136" y1="174.25" x2="150" y2="161" stroke={CYAN_BRIGHT} strokeWidth="1.5" strokeLinecap="round" />
          <line x1="122" y1="150" x2="140.5" y2="155.5" stroke={CYAN_BRIGHT} strokeWidth="1.5" strokeLinecap="round" />
          <line x1="136" y1="125.75" x2="140.5" y2="144.5" stroke={CYAN_BRIGHT} strokeWidth="1.5" strokeLinecap="round" />
          <line x1="164" y1="125.75" x2="150" y2="139" stroke={CYAN_BRIGHT} strokeWidth="1.5" strokeLinecap="round" />
          {animated && (
            <animateTransform attributeName="transform" type="rotate" from="0 150 150" to="360 150 150" dur="22s" repeatCount="indefinite" />
          )}
        </g>

        <circle cx="150" cy="150" r="6" fill={CYAN}>
          {animated && (
            <>
              <animate attributeName="r" values="5;7.5;5" dur="1.6s" repeatCount="indefinite" />
              <animate attributeName="opacity" values="1;0.6;1" dur="1.6s" repeatCount="indefinite" />
            </>
          )}
        </circle>
      </svg>

      {showWordmark && (
        <div style={{ display: "flex", flexDirection: "column", alignItems: vertical ? "center" : "flex-start" }}>
          <span style={wordStyle}>
            <span style={{ color: WORD_LIGHT }}>Threat</span>
            <span style={{ color: CYAN }}>Lens</span>
          </span>
          {animated && <div style={ulineStyle} />}
          {tagline && <span style={tagStyle}>{tagline}</span>}
        </div>
      )}
    </div>
  );
}
