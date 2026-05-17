import { useEffect, useState } from 'react'
import { apiRequest } from '../lib/api'
import FetchState from '../components/FetchState'
import RoleGate from '../components/RoleGate'
import KpiBars from '../components/KpiBars'

export default function Admin(){
  const [comp,setComp]=useState(null)
  const [slo,setSlo]=useState(null)
  const [kpi,setKpi]=useState(null)
  const [loading,setLoading]=useState(true)
  const [error,setError]=useState('')
  useEffect(()=>{
    Promise.all([
      apiRequest('/v1/compliance/checklist'),
      apiRequest('/v1/reliability/slo?total_requests=1000&failed_requests=2'),
      apiRequest('/v1/workqueue'),
      apiRequest('/v1/metrics/kpis'),
    ]).then(([c,s,w,k])=>{setComp(c);setSlo({...s,queue:w.summary});setKpi(k)})
      .catch(e=>setError(e.message))
      .finally(()=>setLoading(false))
  },[])
  return <RoleGate allow={['admin','ops']}><main><h2>Admin / Compliance Dashboard</h2><FetchState loading={loading} error={error}/><h3>KPI Snapshot</h3><KpiBars kpi={kpi}/><pre>{JSON.stringify(kpi,null,2)}</pre><h3>Compliance</h3><pre>{JSON.stringify(comp,null,2)}</pre><h3>Reliability + Queue Metrics</h3><pre>{JSON.stringify(slo,null,2)}</pre></main></RoleGate>
}
