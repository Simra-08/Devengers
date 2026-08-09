import ShinyText from "../reactbits/ShinyText.jsx";

export default function Header() {
  return (
    <header className="hero">
      <div className="hero-glow" />

      <ShinyText
        text="LIFE ADMIN AUTOPILOT"
        className="hero-eyebrow"
        color="#8a90a3"
        shineColor="#f0d9b5"
        speed={3}
      />

      <h1>Your paperwork, filed before it becomes a problem.</h1>

      <p>
        Drop in notices, bills, and emails. The AI reads them, pulls out
        every deadline and action, and stacks them on your desk in order
        of what actually matters.
      </p>
    </header>
  );
}
