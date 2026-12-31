import * as T from 'three'
export const seconds=22
export const tourNames=[[0,'南门进场'],[4,'教学楼群'],[8,'校园中轴'],[11.5,'操场掠影'],[16,'北侧回望'],[19,'全景拉升']]
// [time, east, north, height, heading from north, downward tilt, field of view]
const keys=[
 [0,3,-81,6.4,0,0,43],
 [1.8,3,-62,11.9,0,3,49],
 [3.8,3,-34,18.1,0,8,55],
 [6.2,3,3,24,1,13,58],
 [8.3,3,43,32,-5,17,59],
 [10,9,78,43,-23,22,60],
 [11.8,21,120,52,-53,29,61],
 [13.6,27,164,61,-87,34,61],
 [15.4,26,210,72,-119,34,60],
 [17.2,14,253,89,-148,31,57],
 [18.8,-5,296,122,-166,34,53],
 [20.6,-34,364,212,-185,41,51],
 [22,-53,410,282,-189,46.5,50]
]
function sample(t){
 let i=0
 while(i<keys.length-2&&t>keys[i+1][0])i++
 const a=keys[i],b=keys[i+1],p=keys[Math.max(i-1,0)],q=keys[Math.min(i+2,keys.length-1)]
 const d=b[0]-a[0],u=(t-a[0])/d
 const [,x,y,z,heading,pitch,fov]=a.map((v,j)=>{
   let s=d*(b[j]-p[j])/(b[0]-p[0]),e=q===b?0:d*(q[j]-a[j])/(q[0]-a[0])
   return v+(b[j]-v)*u*u*(3-2*u)+s*u*(1-u)**2-e*(1-u)*u*u
 })
 const r=Math.PI/180
 const quat=new T.Quaternion().setFromEuler(new T.Euler(-pitch*r,-heading*r,0,'YXZ'))
 return [t,x,z,-y,...quat.toArray(),fov]
}
export const poses=Array.from({length:seconds*30+1},(_,i)=>sample(i/30))

const q=new T.Quaternion()
export function flight(cam,t){
 const frame=t*30,i=Math.min(Math.floor(frame),poses.length-2),a=poses[i],b=poses[i+1],f=frame-i
 const mix=k=>T.MathUtils.lerp(a[k],b[k],f)
 cam.position.set(mix(1),mix(2),mix(3))
 cam.quaternion.fromArray(a,4).slerp(q.fromArray(b,4),f)
 cam.fov=mix(8)
 cam.updateProjectionMatrix()
}
