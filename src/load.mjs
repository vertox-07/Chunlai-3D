import model from '../docs/model/manifest.json' with {type:'json'}

export async function loadCampus(label, meter) {
 const total = model.parts.reduce((sum,p)=>sum+p.bytes,0)
 const sizes = model.parts.map(()=>0)
 const chunks = []
 let next = 0
 function update() {
  const loaded = sizes.reduce((sum,n)=>sum+n,0)
  meter.value = loaded/total*90
  label.textContent = '正在载入校园  ·  '+(loaded/1e6).toFixed(1)+' / '+(total/1e6).toFixed(1)+' MB'
 }
 async function worker(){
  while(next < model.parts.length){
   const i = next++
   const {file,bytes} = model.parts[i]
   for(let attempt=0;attempt<3;attempt++){
    const controller = new AbortController()
    let timer
    const watchdog = ()=>{
     clearTimeout(timer)
     timer=setTimeout(()=>controller.abort(),45000)
    }
    try {
     watchdog()
     const res=await fetch('./model/'+file+'?v='+model.parts[i].version,{signal:controller.signal,cache:attempt?'reload':'default'})
     if(!res.ok) throw Error('HTTP '+res.status)
     const reader=res.body.getReader()
     const part=new Uint8Array(bytes)
     sizes[i]=0
     while(true){
      const {done,value}=await reader.read()
      if(done) break
      watchdog()
      part.set(value,sizes[i])
      sizes[i]+=value.byteLength
      update()
     }
     if(sizes[i]!==bytes) throw Error('文件不完整')
     chunks[i]=part
     break
    } catch(error){
     if(attempt===2) throw Error('无法下载模型分块 '+(i+1)+'，请检查网络连接。')
     await new Promise(resolve=>setTimeout(resolve,1000*(attempt+1)))
    } finally {
     clearTimeout(timer)
    }
   }
  }
 }
 update()
 await Promise.all(Array.from({length:4},worker))
 label.textContent='正在解压模型…'
 const stream=new Blob(chunks).stream().pipeThrough(new DecompressionStream('gzip'))
 const bin=await new Response(stream).arrayBuffer()
 if(bin.byteLength!==model.bytes) throw Error('模型不完整')
 label.textContent='正在构建场景与光影…'
 meter.value=96
 return bin
}
