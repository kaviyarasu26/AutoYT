import {pipeline,env} from '@huggingface/transformers'
import {execFileSync} from 'node:child_process'
env.allowRemoteModels=false
env.localModelPath=process.cwd()+'/'
const asr=await pipeline('automatic-speech-recognition','speech',{dtype:'q8'})
const bytes=execFileSync('ffmpeg',['-loglevel','error','-i',process.argv[2],'-ac','1','-ar','16000','-f','f32le','-'],{maxBuffer:500000000})
const input=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4)
const result=await asr(input,{language:'tamil',task:process.argv[3],return_timestamps:true,chunk_length_s:28,stride_length_s:4,chunk_callback:()=>console.error('Decoded segment')})
console.log(JSON.stringify(result.chunks.map(({timestamp:[a,b],text})=>[a,b??input.length/16000,text.trim()])))
