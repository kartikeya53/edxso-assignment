import http from 'k6/http'; import {check} from 'k6';
export const options={vus:50,iterations:50};
export default()=>{const r=http.post('http://localhost:8000/api/generate',null,{headers:{'X-API-Key':__ENV.KEY,'Idempotency-Key':`${__VU}-${Date.now()}`}});check(r,{'202':x=>x.status===202})}
