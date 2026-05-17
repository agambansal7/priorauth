import Link from 'next/link'
import { getClientRole } from '../lib/api'

export default function Home(){
  const role = getClientRole()
  return <main><h1>CardioAuth AI</h1><p>Role: <b>{role}</b></p><ul>
    <li><Link href='/workqueue'>Workqueue</Link></li>
    <li><Link href='/case'>Case Detail</Link></li>
    <li><Link href='/timeline'>Submission Timeline</Link></li>
    <li><Link href='/appeals'>Appeals</Link></li>
    <li><Link href='/admin'>Admin Dashboard</Link></li>
  </ul></main>
}
