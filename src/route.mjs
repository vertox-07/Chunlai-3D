import yard from './yard.json' with {type:'json'}
import angles from './angles.json' with {type:'json'}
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
// Presets use the model's east, north, height coordinates in metres.
export const places=[
 ['全景',-8,74,117,-321,302,37,2],
 ['南门',2.84,-34,3,-77,3.3,45,5.3],
 ['教学区',1,49,4,-212,102,41,10],
 ['门内广场',2,3,1,-28,2.4,63,4.4],
 angles.one,
 angles.science,
 ['楼间通道',-47.62,19,-47.62,-9,1.7,69,1.7],
 angles.two,
 angles.innovation,
 ['中轴路',2.84,86,2.84,-10,1.75,62,1.75],
 ['中庭',28,85,24,12,2,57,8.7],
 angles.office,
 angles.dining,
 ['宿舍区',57,158,-15,101,71,46,6],
 angles.yard,
 ['艺术楼',18,191,-25,211,15,45,9.4],
 ['操场',-46,145,-30,315,79,49,5],
 ['篮球场',-53,126,-49,219,1.75,62,1.75],
 ['跑道',-87,114,-87,185,1.75,58,1.75],
 ['西侧宿舍',-101,157,-63,148,21,52,7],
 ['校区俯视',-10,87,-10,86.99,504,43,0],
 angles.north,angles.southcourt,angles.west,angles.third,angles.second,
 angles.six,angles.five,angles.four,angles.three,angles.inside,
 angles.court07,angles.camphor,angles.corner,angles.passage,angles.pavilion,
 yard.axis,yard.front10,yard.oblique,yard.flat,yard.layout,
 angles.P1,angles.P2,angles.P3,angles.P4,angles.P5,angles.P6,
 ['操场落日',-90,150,-17,136,7.6,43,16.7],
 ['教学楼晚霞',-32,-6,7.4,-17,6.2,48,9.84],
 ['一号楼文化墙',-.5,3.65,5.34,-2.92,1.75,49.43,3.84],
 ['香樟全景',10.7,69,.25,53.3,1.58,57.12,7.06],
 ['课间前院',-21.8,-2.1,-5.6,-12.7,1.65,29.11,2.2],
 ['北岸远眺',-48,320,-47,154,1.76,38.5,22],
 ['门楼与水幕',2.84,-34,2.84,-69.5,1.78,36.5,5.87],
 ['海棠树下',-15.83,-.24,-2.26,-18.5,1.61,40,5.49],
 ['晨光外廊',-8.13,-1.4,7.24,-15.36,1.58,48,7.32],
 ['廊下单车',-14.49,-2.25,-6.62,-6.47,1.34,31,2.16],
 ['走廊内侧',-18.8,-.012,-6.865,-1.825,1.665,39,1.76],
 ['紫藤花廊',19.62,37.2,6.94,37.088,1.34,46,2.94],
 ['南门斜景',2.66,-34.92,-12.94,-61.1,1.63,42,6.5],
 ['响河斜阳',-156,310,5,325,4,50,5]
]
export const photoStops=Object.values(angles).map(p=>places.indexOf(p))
export const lakeSpot=places.length-1
export const lakeNames={warm:'响河余晖',day:'响河晴光',snow:'响河飞雪',night:'响河月色'}
