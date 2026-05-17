import { useState } from 'react'
import { apiRequest } from '../lib/api'
import FetchState from '../components/FetchState'

export default function Timeline(){
  const [events,setEvents]=useState([])
  const [loading,setLoading]=useState(false)
  const [error,setError]=useState('')

  async function demo(){
    setLoading(true);setError('')
    try {
      const sub=await apiRequest('/v1/submissions',{method:'POST',body:JSON.stringify({case_id:'case-demo',patient_id:'123',payer_id:'demo_payer',drug_class:'pcsk9_mab',idempotency_key:'demo-key-12345'})})
      const dec=await apiRequest('/v1/decisions/webhook',{method:'POST',body:JSON.stringify({submission_id:sub.submission_id,approved:false,reason:'need docs'})})
      setEvents([sub,dec])
    } catch(e){ setError(e.message) }
    finally { setLoading(false) }
  }
  return <main><h2>Submission Timeline</h2><button onClick={demo}>Run Demo Timeline</button><FetchState loading={loading} error={error}/><pre>{JSON.stringify(events,null,2)}</pre></main>
}
