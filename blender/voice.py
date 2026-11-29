import json,base64,urllib.request,sys
sc=json.load(open(sys.argv[1])); out=sys.argv[2]
text=" ".join(s['text'] for s in sc['shots'])
req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{sc['voice_id']}/with-timestamps?output_format=mp3_44100_128",
  data=json.dumps({"text":text,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.4,"similarity_boost":0.8,"style":0.35,"speed":1.05}}).encode(),
  headers={"xi-api-key":"proxy-injected","Content-Type":"application/json"})
r=json.load(urllib.request.urlopen(req))
open(out+'.mp3','wb').write(base64.b64decode(r['audio_base64']))
al=r['alignment']; chars=al['characters']; st=al['character_start_times_seconds']; en=al['character_end_times_seconds']
assert ''.join(chars)==text
# words
words=[];i=0
while i<len(chars):
  if chars[i]==' ': i+=1; continue
  j=i
  while j<len(chars) and chars[j]!=' ': j+=1
  words.append({"w":text[i:j],"start":st[i],"end":en[j-1],"ci":i}); i=j
# shots
pos=0;shots=[]
for s in sc['shots']:
  a=text.index(s['text'],pos); b=a+len(s['text']); pos=b
  shots.append({"id":s['id'],"scene":s['scene'],"start":st[a],"end":en[b-1],"text":s['text']})
for k in range(len(shots)):
  shots[k]['cut']= 0.0 if k==0 else shots[k]['start']
dur=en[-1]+0.6
for k in range(len(shots)):
  shots[k]['cut_end']= shots[k+1]['start'] if k+1<len(shots) else dur
json.dump({"duration":dur,"words":words,"shots":shots},open(out+'_timing.json','w'),indent=1)
for s in shots: print(s['id'],round(s['cut'],2),round(s['cut_end']-s['cut'],2),s['scene'])
print('total',round(dur,1))
