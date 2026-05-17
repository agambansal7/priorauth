export default function KpiBars({kpi}) {
  if (!kpi) return null
  const bars = [
    ['First-pass approval', kpi.first_pass_approval_rate_pct || 0],
    ['Appeal rate', kpi.appeal_rate_pct || 0],
    ['Abandonment rate', kpi.abandonment_rate_pct || 0],
  ]
  return <div>{bars.map(([label, value]) => (
    <div key={label} style={{marginBottom:12}}>
      <div>{label}: {value}%</div>
      <div style={{background:'#eee', height:10, width:'100%'}}>
        <div style={{background:'#4f46e5', height:10, width:`${Math.max(0, Math.min(100, value))}%`}} />
      </div>
    </div>
  ))}</div>
}
