// A single AVC video track, constant rate, one chunk, and no audio or B-frames.
const latin=s=>new TextEncoder().encode(s)
const zero=n=>new Uint8Array(n)
const u16=(...v)=>Uint8Array.from(v.flatMap(n=>[n>>>8,n]))
const u32=(...v)=>Uint8Array.from(v.flatMap(n=>[n>>>24,n>>>16,n>>>8,n]))
function concat(...parts){
 const data=zero(parts.reduce((s,p)=>s+p.byteLength,0))
 let i=0
 for(const p of parts){data.set(p,i);i+=p.byteLength}
 return data
}
function box(id,...parts){
 return concat(u32(8+parts.reduce((s,p)=>s+p.byteLength,0)),latin(id),...parts)
}
function movie({width,height,rate,desc,samples,keys}){
 const matrix=u32(65536,0,0,0,65536,0,0,0,1073741824)
 const count=samples.length,scale=60000,duration=count*scale/rate
 const ftyp=box('ftyp',latin('isom'),u32(512),latin('isomiso2avc1mp41'))
 const mvhd=box('mvhd',zero(12),u32(scale,duration,65536),u16(256),zero(10),matrix,zero(24),u32(2))
 const tkhd=box('tkhd',u32(7,0,0,1,0,duration),zero(16),matrix,u32(width*65536,height*65536))
 const mdhd=box('mdhd',zero(12),u32(scale,duration),u16(0x55c4,0))
 const hdlr=box('hdlr',zero(8),latin('vide'),zero(12),latin('VideoHandler'),zero(1))
 const vmhd=box('vmhd',u32(1),zero(8))
 const dinf=box('dinf',box('dref',u32(0,1),box('url ',u32(1))))
 const avc1=box('avc1',zero(6),u16(1),zero(16),u16(width,height),u32(72<<16,72<<16,0),u16(1),zero(32),u16(24,65535),box('avcC',desc))
 const tables=[
   box('stsd',u32(0,1),avc1),
   box('stts',u32(0,1,count,scale/rate)),
   box('stss',u32(0,keys.length,...keys)),
   box('stsc',u32(0,1,1,count,1)),
   box('stsz',u32(0,0,count,...samples.map(s=>s.byteLength)))
 ]
 const moov=offset=>box('moov',mvhd,box('trak',tkhd,box('mdia',mdhd,hdlr,box('minf',vmhd,dinf,box('stbl',...tables,box('stco',u32(0,1,offset)))))))
 const meta=moov(ftyp.byteLength+moov(0).byteLength+8)
 return new Blob([ftyp,meta,u32(8+samples.reduce((s,p)=>s+p.length,0)),latin('mdat'),...samples],{type:'video/mp4'})
}
export async function encodeTour(canvas,seconds,prepare,paint,progress,cancelled){
 if(!globalThis.VideoEncoder||!globalThis.VideoFrame)throw Error('请用支持视频编码的 Chrome 或 Edge 打开此文件')
 let config
 for(const [width,height,framerate,bitrate,codec] of [[1920,1080,60,24000000,'avc1.42002a'],[1920,1080,30,16000000,'avc1.420028'],[1280,720,30,9500000,'avc1.42001f']]){
  const candidate={width,height,framerate,bitrate,codec,latencyMode:'realtime',avc:{format:'avc'}}
  if((await VideoEncoder.isConfigSupported(candidate)).supported){config=candidate;break}
 }
 if(!config)throw Error('当前浏览器没有可用的 H.264 编码器')
 const {width,height,framerate:rate}=config
 const samples=[],keys=[]
 let error,desc
 const encoder=new VideoEncoder({
  output(chunk,meta){
   if(meta?.decoderConfig?.description)desc=new Uint8Array(meta.decoderConfig.description).slice()
   if(Math.abs(chunk.timestamp-Math.round(samples.length*1000000/rate))>1)error=Error('编码器没有按时间顺序输出全部画面')
   if(chunk.type==='key')keys.push(samples.length+1)
   const bytes=new Uint8Array(chunk.byteLength)
   chunk.copyTo(bytes);samples.push(bytes)
  },error(e){error=e}
 })
 const yieldTask=()=>new Promise(resolve=>setTimeout(resolve,0))
 try{
  encoder.configure(config)
  prepare(width,height)
  const total=seconds*rate,stamp=i=>Math.round(i*1000000/rate)
  for(let i=0;i<total;i++){
   if(i%6===0){progress(i,total,width,height,rate);await yieldTask()}
   while(encoder.encodeQueueSize>3&&!error&&!cancelled())await yieldTask()
   if(cancelled())return null
   if(error)throw error
   paint(i/rate)
   const frame=new VideoFrame(canvas,{timestamp:stamp(i),duration:stamp(i+1)-stamp(i)})
   try{encoder.encode(frame,{keyFrame:i%(rate*2)===0})}finally{frame.close()}
  }
  await encoder.flush()
  if(error)throw error
  if(cancelled())return null
  if(!desc||samples.length!==total||keys[0]!==1)throw Error('导出画面不完整，请重试')
  return movie({width,height,rate,desc,samples,keys})
 }finally{if(encoder.state!=='closed')encoder.close()}
}
