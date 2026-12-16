import {createRoot} from 'react-dom/client'
import Chart from '../src/charts/Chart'
export function draw(data) {
 const mount=document.createElement('div')
 mount.id='sample-test'
 document.body.append(mount)
 createRoot(mount).render(<><Chart q={{data}}/><Chart q={{data}} metric={2} bar/></>)
}