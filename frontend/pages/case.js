import { useRouter } from 'next/router'
import { useState } from 'react'
import { apiRequest } from '../lib/api'
import FetchState from '../components/FetchState'

export default function Case(){
  const router = useRouter()
  const caseId = router.query.case_id || 'sample-case'
  const [packet,setPacket]=useState(null)
  const [loading,setLoading]=useState(false)
  const [error,setError]=useState('')

  const run=async()=>{
    setLoading(true);setError('')
    const payload={drug_class:'pcsk9_mab',epic_fhir_payload:{patient:{id:'123'},conditions:[{code:'I25.10'}],observations:[{type:'lab',name:'LDL-C',value:120,unit:'mg/dL',date:'2026-05-01'}],medications:[{name:'High intensity statin'},{name:'Ezetimibe'}]}}
    try { const out = await apiRequest('/v1/evaluations',{method:'POST',body:JSON.stringify(payload)}); setPacket({...out, selected_case_id: caseId}) }
    catch(e){ setError(e.message) }
    finally{ setLoading(false) }
  }
  return <main><h2>Case Detail / Checklist</h2><p>Case ID: {caseId}</p><button onClick={run}>Load Sample Case</button><FetchState loading={loading} error={error}/><pre>{JSON.stringify(packet,null,2)}</pre></main>
}
