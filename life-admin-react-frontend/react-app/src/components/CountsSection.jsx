import CountUp from "../reactbits/CountUp.jsx";

export default function CountsSection({ counts }) {
  const items = [
    { key: "today", label: "Today", className: "count-today", value: counts.today },
    { key: "upcoming", label: "Upcoming", className: "count-upcoming", value: counts.upcoming },
    { key: "overdue", label: "Overdue", className: "count-overdue", value: counts.overdue }
  ];

  return (
    <section className="counts">
      {items.map((item) => (
        <div className={`count-card ${item.className}`} key={item.key}>
          <div className="count-label">{item.label}</div>
          <div className="count-value">
            <CountUp to={item.value} duration={1} />
          </div>
        </div>
      ))}
    </section>
  );
}
